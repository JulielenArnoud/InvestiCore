"""Rotas HTTP de Dossiê (RF03 / RF22 · UC03 / UC22)."""

from __future__ import annotations

from functools import lru_cache
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from app.auth.dependencies import require_role
from app.domain.roles import Role
from app.application.ports.dossier_repository import DossierRepository
from app.application.use_cases.create_dossier import CreateDossierInput, CreateDossierUseCase
from app.application.use_cases.link_entity_to_dossier import (
    LinkEntityToDossierInput,
    LinkEntityToDossierUseCase,
)
from app.infrastructure.repositories.in_memory_dossier_repository import (
    InMemoryDossierRepository,
)
from app.presentation.api.v1.investigated_entities import (
    get_investigated_entity_repository,
)
from app.presentation.api.v1.investigation_requests import (
    get_investigation_request_repository,
)
from app.presentation.api.v1.schemas.dossier_schema import (
    CreateDossierBody,
    DossierResponse,
    LinkEntityBody,
)

router = APIRouter(prefix="/dossiers", tags=["Dossiers"])

_STAFF_ROLES = (
    Role.BACKOFFICE_ANALYST,
    Role.HEAD_OF_INVESTIGATION,
    Role.INVESTIGATOR,
    Role.FORENSIC_EXPERT,
)


@lru_cache
def get_dossier_repository() -> DossierRepository:
    """Fornece o repositório de dossiês usado pela API.

    Mesmo padrão dos outros repositórios em memória, uma única
    instância por processo até existir um banco de dados de verdade.
    """

    return InMemoryDossierRepository()


@router.post(
    "",
    dependencies=[Depends(require_role(Role.BACKOFFICE_ANALYST))],
    response_model=DossierResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Criar um dossiê a partir de uma solicitação",
)
def create_dossier(
    body: CreateDossierBody,
    dossier_repository: DossierRepository = Depends(get_dossier_repository),
    investigation_request_repository=Depends(get_investigation_request_repository),
) -> DossierResponse:
    use_case = CreateDossierUseCase(dossier_repository, investigation_request_repository)
    try:
        dossier = use_case.execute(
            CreateDossierInput(
                investigation_request_id=body.investigation_request_id,
                observations=body.observations,
            )
        )
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error))

    return DossierResponse.from_entity(dossier)


@router.post(
    "/{dossier_id}/entities",
    dependencies=[Depends(require_role(Role.BACKOFFICE_ANALYST))],
    response_model=DossierResponse,
    summary="Vincular uma entidade investigada ao dossiê",
)
def link_entity_to_dossier(
    dossier_id: UUID,
    body: LinkEntityBody,
    dossier_repository: DossierRepository = Depends(get_dossier_repository),
    entity_repository=Depends(get_investigated_entity_repository),
) -> DossierResponse:
    use_case = LinkEntityToDossierUseCase(dossier_repository, entity_repository)
    try:
        dossier = use_case.execute(
            LinkEntityToDossierInput(dossier_id=dossier_id, entity_id=body.entity_id)
        )
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error))

    return DossierResponse.from_entity(dossier)


@router.get(
    "/{dossier_id}",
    dependencies=[Depends(require_role(*_STAFF_ROLES))],
    response_model=DossierResponse,
    summary="Consultar um dossiê e suas entidades vinculadas",
)
def get_dossier(
    dossier_id: UUID,
    dossier_repository: DossierRepository = Depends(get_dossier_repository),
) -> DossierResponse:
    dossier = dossier_repository.find_by_id(dossier_id)
    if dossier is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dossiê não encontrado.")
    return DossierResponse.from_entity(dossier)


@router.get(
    "",
    dependencies=[Depends(require_role(*_STAFF_ROLES))],
    response_model=list[DossierResponse],
    summary="Listar dossiês registrados",
)
def list_dossiers(
    dossier_repository: DossierRepository = Depends(get_dossier_repository),
) -> list[DossierResponse]:
    return [DossierResponse.from_entity(dossier) for dossier in dossier_repository.list_all()]

