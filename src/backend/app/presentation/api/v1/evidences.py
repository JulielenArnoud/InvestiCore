"""HTTP routes for Evidence (RF18 / UC16) and for audited queries (RF12 / UC12)."""

from __future__ import annotations

from functools import lru_cache
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import Response

from app.application.ports.audit_log_repository import AuditLogRepository
from app.application.ports.evidence_repository import EvidenceRepository
from app.application.use_cases.query_evidence import QueryEvidenceUseCase
from app.application.use_cases.submit_evidence import (
    SubmitEvidenceInput,
    SubmitEvidenceUseCase,
)
from app.auth.dependencies import require_role
from app.domain.evidence import (
    CorruptedFileError,
    FileTooLargeError,
    UnsupportedFileTypeError,
)
from app.domain.roles import Role
from app.infrastructure.database.models.user_model import UserModel as User
from app.infrastructure.repositories.in_memory_audit_log_repository import (
    InMemoryAuditLogRepository,
)
from app.infrastructure.repositories.in_memory_evidence_repository import (
    InMemoryEvidenceRepository,
)
from app.presentation.api.v1.dossiers import get_dossier_repository
from app.presentation.api.v1.schemas.evidence_schema import (
    AuditLogEntryResponse,
    EvidenceResponse,
)

router = APIRouter(prefix="/evidences", tags=["Evidences"])

_EVIDENCE_READERS = (Role.INVESTIGATOR, Role.FORENSIC_EXPERT)


# Repositórios em memória (uma instância por processo via lru_cache): evidências
# e trilha de auditoria se perdem quando o servidor reinicia.
@lru_cache
def get_evidence_repository() -> EvidenceRepository:
    """Provides the evidence repository used by the API."""
    return InMemoryEvidenceRepository()


@lru_cache
def get_audit_log_repository() -> AuditLogRepository:
    """Provides the audit log repository used by the API."""
    return InMemoryAuditLogRepository()


@router.post(
    "",
    response_model=EvidenceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Enviar uma evidência para um dossiê",
)
async def submit_evidence(
    dossier_id: UUID = Form(...),
    file: UploadFile = File(...),
    current_user: User = Depends(require_role(Role.FORENSIC_EXPERT)),
    evidence_repository: EvidenceRepository = Depends(get_evidence_repository),
    dossier_repository=Depends(get_dossier_repository),
) -> EvidenceResponse:
    # O arquivo é lido inteiro em memória; o limite de 25 MB só é checado depois,
    # na entidade Evidence.
    content = await file.read()

    use_case = SubmitEvidenceUseCase(evidence_repository, dossier_repository)
    try:
        evidence = use_case.execute(
            SubmitEvidenceInput(
                dossier_id=dossier_id,
                filename=file.filename or "",
                content_type=file.content_type or "",
                content=content,
                uploaded_by=current_user.email,
            )
        )
    # As exceções específicas herdam de ValueError, por isso vêm antes dele.
    except UnsupportedFileTypeError as error:
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail=str(error))
    except FileTooLargeError as error:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail=str(error))
    except CorruptedFileError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error))
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error))

    return EvidenceResponse.from_entity(evidence)


@router.get(
    "",
    response_model=list[EvidenceResponse],
    summary="Listar evidências de um dossiê (gera log de auditoria por evidência)",
)
def list_evidences(
    dossier_id: UUID,
    current_user: User = Depends(require_role(*_EVIDENCE_READERS)),
    evidence_repository: EvidenceRepository = Depends(get_evidence_repository),
    audit_log_repository: AuditLogRepository = Depends(get_audit_log_repository),
) -> list[EvidenceResponse]:
    use_case = QueryEvidenceUseCase(evidence_repository, audit_log_repository)
    evidences = use_case.list_evidences(dossier_id, current_user.email)
    return [EvidenceResponse.from_entity(evidence) for evidence in evidences]


@router.get(
    "/{evidence_id}",
    response_model=EvidenceResponse,
    summary="Consultar os metadados de uma evidência (gera log de auditoria)",
)
def get_evidence(
    evidence_id: UUID,
    current_user: User = Depends(require_role(*_EVIDENCE_READERS)),
    evidence_repository: EvidenceRepository = Depends(get_evidence_repository),
    audit_log_repository: AuditLogRepository = Depends(get_audit_log_repository),
) -> EvidenceResponse:
    use_case = QueryEvidenceUseCase(evidence_repository, audit_log_repository)
    try:
        evidence = use_case.get_evidence(evidence_id, current_user.email)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    return EvidenceResponse.from_entity(evidence)


@router.get(
    "/{evidence_id}/audit-log",
    response_model=list[AuditLogEntryResponse],
    summary="Consultar a trilha de auditoria de uma evidência",
)
def get_evidence_audit_log(
    evidence_id: UUID,
    _current_user: User = Depends(require_role(*_EVIDENCE_READERS)),
    audit_log_repository: AuditLogRepository = Depends(get_audit_log_repository),
) -> list[AuditLogEntryResponse]:
    entries = audit_log_repository.list_by_evidence(evidence_id)
    return [AuditLogEntryResponse.from_entity(entry) for entry in entries]


@router.get(
    "/{evidence_id}/download",
    summary="Baixar o arquivo original da evidência (gera log de auditoria)",
)
def download_evidence(
    evidence_id: UUID,
    current_user: User = Depends(require_role(*_EVIDENCE_READERS)),
    evidence_repository: EvidenceRepository = Depends(get_evidence_repository),
    audit_log_repository: AuditLogRepository = Depends(get_audit_log_repository),
) -> Response:
    use_case = QueryEvidenceUseCase(evidence_repository, audit_log_repository)
    try:
        evidence = use_case.get_evidence(
            evidence_id,
            current_user.email,
            action="downloaded",
        )
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))

    if not evidence.verify_integrity():
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Falha de integridade detectada no arquivo armazenado.",
        )

    return Response(
        content=evidence.content,
        media_type=evidence.content_type,
        headers={"Content-Disposition": f'attachment; filename="{evidence.filename}"'},
    )