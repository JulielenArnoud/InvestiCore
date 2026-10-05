"""Rota HTTP: POST /investigation-requests (RF09 / UC09)."""

from __future__ import annotations

from functools import lru_cache

from fastapi import APIRouter, Depends, HTTPException, status

from app.application.ports.investigation_request_repository import (
    InvestigationRequestRepository,
)
from app.application.use_cases.create_investigation_request import (
    CreateInvestigationRequestInput,
    CreateInvestigationRequestUseCase,
)
from app.auth.dependencies import require_role
from app.domain.roles import Role
from app.infrastructure.repositories.in_memory_investigation_request_repository import (
    InMemoryInvestigationRequestRepository,
)
from app.presentation.api.v1.schemas.investigation_request_schema import (
    CreateInvestigationRequestBody,
    InvestigationRequestResponse,
)

router = APIRouter(prefix="/investigation-requests", tags=["Investigation Requests"])


@lru_cache
def get_investigation_request_repository() -> InvestigationRequestRepository:
    """Fornece o repositório de solicitações usado pela API.

    O cache garante uma única instância por processo enquanto não
    existe um banco de dados de verdade (ver Issue 03). Trocar para
    uma implementação persistente exige apenas substituir o retorno
    desta função, sem alterar o caso de uso nem a rota.
    """

    return InMemoryInvestigationRequestRepository()


def get_create_investigation_request_use_case(
    repository: InvestigationRequestRepository = Depends(
        get_investigation_request_repository
    ),
) -> CreateInvestigationRequestUseCase:
    """Monta o caso de uso de criação injetando o repositório."""

    return CreateInvestigationRequestUseCase(repository)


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