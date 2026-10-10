"""HTTP route: POST /investigation-requests (RF09 / UC09)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.application.ports.investigation_request_repository import (
    InvestigationRequestRepository,
)
from app.application.use_cases.create_investigation_request import (
    CreateInvestigationRequestInput,
    CreateInvestigationRequestUseCase,
)
from app.auth.dependencies import require_role
from app.domain.roles import Role
from app.infrastructure.database.session import get_db
from app.infrastructure.repositories.sqlalchemy_investigation_request_repository import (
    SqlAlchemyInvestigationRequestRepository,
)
from app.presentation.api.v1.schemas.investigation_request_schema import (
    CreateInvestigationRequestBody,
    InvestigationRequestResponse,
)

router = APIRouter(prefix="/investigation-requests", tags=["Investigation Requests"])


def get_investigation_request_repository(
    session: Session = Depends(get_db),
) -> InvestigationRequestRepository:
    return SqlAlchemyInvestigationRequestRepository(session)


def get_create_investigation_request_use_case(
    repository: InvestigationRequestRepository = Depends(
        get_investigation_request_repository
    ),
) -> CreateInvestigationRequestUseCase:
    """Builds the creation use case by injecting the repository."""

    return CreateInvestigationRequestUseCase(repository)


# Rota pública (sem require_role): qualquer pessoa pode enviar uma solicitação.
@router.post(
    "",
    response_model=InvestigationRequestResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar uma solicitação de investigação",
)
def create_investigation_request(
    body: CreateInvestigationRequestBody,
    use_case: CreateInvestigationRequestUseCase = Depends(
        get_create_investigation_request_use_case
    ),
) -> InvestigationRequestResponse:
    try:
        input_data = CreateInvestigationRequestInput(
            case_description=body.case_description,
            client_name=body.client_name,
            consent_given=body.consent_given,
        )
        request = use_case.execute(input_data)
    except ValueError as error:
        # Cenário de erro I do UC09. Dado obrigatório ausente ou inválido.
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error))

    return InvestigationRequestResponse.from_entity(request)


@router.get(
    "",
    dependencies=[Depends(require_role(Role.BACKOFFICE_ANALYST))],
    response_model=list[InvestigationRequestResponse],
    summary="Listar solicitações registradas (uso do Back-Office Analyst)",
)
def list_investigation_requests(
    repository: InvestigationRequestRepository = Depends(
        get_investigation_request_repository
    ),
) -> list[InvestigationRequestResponse]:
    return [
        InvestigationRequestResponse.from_entity(request)
        for request in repository.list_all()
    ]