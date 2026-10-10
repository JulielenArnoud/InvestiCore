from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from app.application.use_cases.forensic_extraction import ForensicExtractionUseCase
from app.auth.dependencies import require_role
from app.domain.roles import Role
from app.infrastructure.database.models.user_model import UserModel as User
from app.infrastructure.adapters.simulated_forensic_extraction_adapter import (
    SimulatedForensicExtractionAdapter,
)

router = APIRouter(prefix="/forensic-extractions", tags=["forensic extractions"])
# Instância única no nível do módulo: o progresso das extrações fica na memória
# deste processo e se perde ao reiniciar o servidor.
use_case = ForensicExtractionUseCase(SimulatedForensicExtractionAdapter())


class ForensicExtractionRequest(BaseModel):
    case_id: int
    device_id: str


class StartExtractionResponse(BaseModel):
    extraction_id: str


class ExtractionProgressResponse(BaseModel):
    extraction_id: str
    status: str
    percentage: int
    report: dict[str, str | int] | None = None


@router.post("", response_model=StartExtractionResponse, status_code=status.HTTP_202_ACCEPTED)
def start_extraction(
    payload: ForensicExtractionRequest,
    user: User = Depends(require_role(Role.FORENSIC_EXPERT)),
) -> StartExtractionResponse:
    return StartExtractionResponse(
        extraction_id=use_case.start(payload.case_id, payload.device_id)
    )


@router.get("/{extraction_id}", response_model=ExtractionProgressResponse)
def get_extraction_progress(
    extraction_id: str,
    user: User = Depends(require_role(Role.FORENSIC_EXPERT)),
) -> ExtractionProgressResponse:
    try:
        progress = use_case.get_progress(extraction_id)
    except KeyError as error:
        raise HTTPException(status_code=404, detail="Extracao nao encontrada.") from error

    report = None
    if progress.report:
        report = {
            "summary": progress.report.summary,
            "recovered_files": progress.report.recovered_files,
            "integrity_hash": progress.report.integrity_hash,
        }
    return ExtractionProgressResponse(
        extraction_id=progress.extraction_id,
        status=progress.status.value,
        percentage=progress.percentage,
        report=report,
    )
