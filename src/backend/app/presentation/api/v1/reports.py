"""Authenticated HTTP interface for diligence report submission and review."""

import hashlib
from typing import Annotated
from urllib.parse import quote

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import Response
from pydantic import BaseModel, field_validator
from sqlalchemy.orm import Session

from app.application.dtos.diligence_report_dto import DiligenceReportResponse
from app.application.ports.diligence_report_repository import (
    DiligenceReportRepository as DiligenceReportRepositoryPort,
)
from app.application.ports.diligence_report_repository import (
    ReportConflictError,
    ReportNotFoundError,
)
from app.application.ports.report_attachment_storage import ReportAttachmentStorage
from app.application.use_cases.get_diligence_report import GetDiligenceReportUseCase
from app.application.use_cases.list_pending_reports import ListPendingReportsUseCase
from app.application.use_cases.review_diligence_report import (
    ReviewDiligenceReportUseCase,
)
from app.application.use_cases.submit_diligence_report import (
    ReportUpload,
    SubmitDiligenceReportUseCase,
)
from app.application.use_cases.update_diligence_report import (
    UpdateDiligenceReportUseCase,
)
from app.auth.dependencies import get_current_user, require_role
from app.core.config import settings
from app.domain.diligence_report import DiligenceReportStatus
from app.domain.evidence import MAX_FILE_SIZE_BYTES
from app.domain.roles import Role
from app.infrastructure.database.models.user_model import UserModel
from app.infrastructure.database.repositories.diligence_report_repository import (
    DiligenceReportRepository,
)
from app.infrastructure.database.session import get_db
from app.infrastructure.repositories.sqlalchemy_access_denied_log_repository import (
    AccessDeniedLogRepository,
)
from app.infrastructure.storage.local_report_attachment_storage import (
    LocalReportAttachmentStorage,
)

router = APIRouter(tags=["Diligence reports"])


class RevisionCommentRequest(BaseModel):
    comment: str

    @field_validator("comment")
    @classmethod
    def require_comment(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("O comentário da revisão é obrigatório.")
        return value


def get_report_repository(db: Annotated[Session, Depends(get_db)]) -> DiligenceReportRepositoryPort:
    return DiligenceReportRepository(db)


def get_attachment_storage() -> ReportAttachmentStorage:
    return LocalReportAttachmentStorage(
        settings.REPORT_ATTACHMENT_DIR, settings.FIELD_ENCRYPTION_KEY
    )


def _report_response(
    report_id: int, repository: DiligenceReportRepositoryPort
) -> DiligenceReportResponse:
    details = GetDiligenceReportUseCase(repository).execute(report_id)
    return DiligenceReportResponse.from_details(details)


def _log_denied_report_access(db: Session, request: Request, user: UserModel) -> None:
    # Mesmo registro feito pelo require_role nas demais rotas protegidas.
    AccessDeniedLogRepository(db).append(
        user=user,
        method=request.method,
        path=request.url.path,
        required_roles=[Role.HEAD_OF_INVESTIGATION.value, Role.INVESTIGATOR.value],
    )


def _raise_submission_error(
    error: LookupError | PermissionError | ReportConflictError | ValueError,
) -> None:
    if isinstance(error, LookupError):
        raise HTTPException(status_code=404, detail=str(error)) from error
    if isinstance(error, PermissionError):
        raise HTTPException(status_code=403, detail=str(error)) from error
    if isinstance(error, ReportConflictError):
        raise HTTPException(status_code=409, detail=str(error)) from error
    if isinstance(error, ValueError):
        raise HTTPException(status_code=422, detail=str(error)) from error
    raise error


async def _read_uploads(files: list[UploadFile] | None) -> list[ReportUpload]:
    uploads = []
    for file in files or []:
        content = await file.read(MAX_FILE_SIZE_BYTES + 1)
        if len(content) > MAX_FILE_SIZE_BYTES:
            raise HTTPException(
                status_code=413,
                detail=f"O arquivo {file.filename!r} excede o limite de 25 MB.",
            )
        uploads.append(
            ReportUpload(
                filename=file.filename or "",
                content_type=file.content_type or "",
                content=content,
            )
        )
    return uploads


@router.post(
    "/tasks/{task_id}/reports",
    response_model=DiligenceReportResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Submeter relatório de diligência (UC02)",
)
async def submit_report(
    task_id: int,
    content: Annotated[str, Form(min_length=1)],
    current_user: Annotated[UserModel, Depends(require_role(Role.INVESTIGATOR))],
    repository: Annotated[DiligenceReportRepositoryPort, Depends(get_report_repository)],
    storage: Annotated[ReportAttachmentStorage, Depends(get_attachment_storage)],
    expense_ids: Annotated[list[int] | None, Form()] = None,
    files: Annotated[list[UploadFile] | None, File()] = None,
):
    uploads = await _read_uploads(files)
    try:
        report = SubmitDiligenceReportUseCase(repository, storage).execute(
            task_id=task_id,
            investigator_id=current_user.id,
            content=content,
            expense_ids=expense_ids or [],
            uploads=uploads,
        )
    except (LookupError, PermissionError, ReportConflictError, ValueError) as error:
        _raise_submission_error(error)
    return _report_response(report.report_id, repository)


@router.put(
    "/reports/{report_id}",
    response_model=DiligenceReportResponse,
    summary="Atualizar e reenviar relatório devolvido",
)
async def update_report(
    report_id: int,
    content: Annotated[str, Form(min_length=1)],
    current_user: Annotated[UserModel, Depends(require_role(Role.INVESTIGATOR))],
    repository: Annotated[DiligenceReportRepositoryPort, Depends(get_report_repository)],
    storage: Annotated[ReportAttachmentStorage, Depends(get_attachment_storage)],
    expense_ids: Annotated[list[int] | None, Form()] = None,
    files: Annotated[list[UploadFile] | None, File()] = None,
):
    uploads = await _read_uploads(files)
    try:
        report = UpdateDiligenceReportUseCase(repository, storage).execute(
            report_id=report_id,
            investigator_id=current_user.id,
            content=content,
            expense_ids=expense_ids or [],
            uploads=uploads,
        )
    except (LookupError, PermissionError, ReportConflictError, ValueError) as error:
        _raise_submission_error(error)
    return _report_response(report.report_id, repository)


@router.get(
    "/reports/pending",
    response_model=list[DiligenceReportResponse],
    summary="Listar relatórios aguardando aprovação",
)
def list_pending_reports(
    _current_user: Annotated[UserModel, Depends(require_role(Role.HEAD_OF_INVESTIGATION))],
    repository: Annotated[DiligenceReportRepositoryPort, Depends(get_report_repository)],
):
    details = ListPendingReportsUseCase(repository).execute()
    return [DiligenceReportResponse.from_details(item) for item in details]


@router.get(
    "/reports/{report_id}",
    response_model=DiligenceReportResponse,
    summary="Consultar relatório de diligência",
)
def get_report(
    report_id: int,
    request: Request,
    current_user: Annotated[UserModel, Depends(get_current_user)],
    repository: Annotated[DiligenceReportRepositoryPort, Depends(get_report_repository)],
    db: Annotated[Session, Depends(get_db)],
):
    try:
        details = GetDiligenceReportUseCase(repository).execute(report_id)
    except ReportNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    report = details.report
    is_head = current_user.role is Role.HEAD_OF_INVESTIGATION
    is_owner_in_revision = (
        current_user.role is Role.INVESTIGATOR
        and current_user.id == report.investigator_id
        and report.status is DiligenceReportStatus.NEEDS_REVISION
    )
    if not (is_head or is_owner_in_revision):
        _log_denied_report_access(db, request, current_user)
        raise HTTPException(status_code=403, detail="Acesso não autorizado ao relatório.")
    return DiligenceReportResponse.from_details(details)


@router.post(
    "/reports/{report_id}/approve",
    response_model=DiligenceReportResponse,
    summary="Aprovar relatório e concluir tarefa",
)
def approve_report(
    report_id: int,
    current_user: Annotated[UserModel, Depends(require_role(Role.HEAD_OF_INVESTIGATION))],
    repository: Annotated[DiligenceReportRepositoryPort, Depends(get_report_repository)],
):
    try:
        ReviewDiligenceReportUseCase(repository).approve(report_id, current_user.id)
        return _report_response(report_id, repository)
    except ReportNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ReportConflictError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error


@router.post(
    "/reports/{report_id}/request-revision",
    response_model=DiligenceReportResponse,
    summary="Solicitar revisão de relatório",
)
def request_report_revision(
    report_id: int,
    payload: RevisionCommentRequest,
    current_user: Annotated[UserModel, Depends(require_role(Role.HEAD_OF_INVESTIGATION))],
    repository: Annotated[DiligenceReportRepositoryPort, Depends(get_report_repository)],
):
    try:
        ReviewDiligenceReportUseCase(repository).request_revision(
            report_id, current_user.id, payload.comment
        )
        return _report_response(report_id, repository)
    except ReportNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ReportConflictError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error


@router.get(
    "/reports/{report_id}/attachments/{attachment_id}",
    summary="Baixar anexo de relatório",
)
def download_report_attachment(
    report_id: int,
    attachment_id: int,
    request: Request,
    current_user: Annotated[UserModel, Depends(get_current_user)],
    repository: Annotated[DiligenceReportRepositoryPort, Depends(get_report_repository)],
    storage: Annotated[ReportAttachmentStorage, Depends(get_attachment_storage)],
    db: Annotated[Session, Depends(get_db)],
):
    report = repository.find_report(report_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Relatório não encontrado.")
    is_head = current_user.role is Role.HEAD_OF_INVESTIGATION
    is_owner_in_revision = (
        current_user.role is Role.INVESTIGATOR
        and current_user.id == report.investigator_id
        and report.status is DiligenceReportStatus.NEEDS_REVISION
    )
    if not (is_head or is_owner_in_revision):
        _log_denied_report_access(db, request, current_user)
        raise HTTPException(status_code=403, detail="Acesso não autorizado ao anexo.")
    attachment = next(
        (item for item in report.attachments if item.attachment_id == attachment_id),
        None,
    )
    if attachment is None:
        raise HTTPException(status_code=404, detail="Anexo não encontrado.")
    try:
        content = storage.read(attachment.storage_key)
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail="Arquivo não encontrado.") from error
    actual_checksum = hashlib.sha256(content).hexdigest()
    if actual_checksum != attachment.checksum.removeprefix("sha256:"):
        raise HTTPException(status_code=500, detail="Falha de integridade do anexo.")
    try:
        repository.record_attachment_download(report_id, attachment_id, current_user.id)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    encoded_filename = quote(attachment.filename)
    return Response(
        content=content,
        media_type=attachment.content_type,
        headers={"Content-Disposition": f"inline; filename*=UTF-8''{encoded_filename}"},
    )
