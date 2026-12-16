
"""HTTP routes for investigation requests (RF09 / UC09).

POST  /investigation-requests              -> client registers the request
GET   /investigation-requests              -> lists the requests (triage)
PATCH /investigation-requests/{id}/status  -> manager accepts or rejects
"""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.application.ports.investigation_request_repository import (
    InvestigationRequestRepository,
)
from app.application.use_cases.create_investigation_request import (
    CreateInvestigationRequestInput,
    CreateInvestigationRequestUseCase,
)
from app.application.use_cases.decide_investigation_request import (
    DecideInvestigationRequestUseCase,
    InvestigationRequestNotFoundError,
)
from app.auth.dependencies import require_role
from app.domain.investigation_request import RequestAlreadyDecidedError
from app.domain.roles import Role
from app.infrastructure.database.session import get_db
from app.infrastructure.repositories.sqlalchemy_investigation_request_repository import (
    SqlAlchemyInvestigationRequestRepository,
)
from app.presentation.api.v1.schemas.investigation_request_schema import (
    CreateInvestigationRequestBody,
    DecideInvestigationRequestBody,
    InvestigationRequestResponse,
)


router = APIRouter(prefix="/investigation-requests", tags=["Investigation Requests"])

# Perfis que podem aceitar ou recusar solicitações.
_TRIAGE_ROLES = (Role.BACKOFFICE_ANALYST, Role.HEAD_OF_INVESTIGATION)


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


def get_decide_investigation_request_use_case(
    repository: InvestigationRequestRepository = Depends(
        get_investigation_request_repository
    ),
) -> DecideInvestigationRequestUseCase:
    """Builds the triage use case by injecting the repository."""

    return DecideInvestigationRequestUseCase(repository)


# Rota pública: qualquer pessoa pode enviar uma solicitação.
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
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    return InvestigationRequestResponse.from_entity(request)


# Somente o Back-Office Analyst pode listar as solicitações.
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


# Ambos os perfis de triagem podem aceitar ou recusar solicitações.
@router.patch(
    "/{request_id}/status",
    dependencies=[Depends(require_role(*_TRIAGE_ROLES))],
    response_model=InvestigationRequestResponse,
    summary="Aceitar ou recusar uma solicitação (triagem)",
)
def decide_investigation_request(
    request_id: UUID,
    body: DecideInvestigationRequestBody,
    use_case: DecideInvestigationRequestUseCase = Depends(
        get_decide_investigation_request_use_case
    ),
) -> InvestigationRequestResponse:
    try:
        if body.decision == "accepted":
            decided = use_case.accept(request_id)
        else:
            decided = use_case.reject(request_id, body.reason)
    except InvestigationRequestNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        )
    except RequestAlreadyDecidedError as error:
        # Precisa vir antes de ValueError, pois herda dele.
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    return InvestigationRequestResponse.from_entity(decided)
