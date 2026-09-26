"""Rotas HTTP de Dossiê (RF03 / RF22 · UC03 / UC22)."""

from __future__ import annotations

from functools import lru_cache
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from app.application.ports.dossie_repository import DossieRepository
from app.application.use_cases.create_dossie import CreateDossieInput, CreateDossieUseCase
from app.application.use_cases.link_entity_to_dossie import (
    LinkEntityToDossieInput,
    LinkEntityToDossieUseCase,
)
from app.infrastructure.repositories.in_memory_dossie_repository import (
    InMemoryDossieRepository,
)
from app.interface.api.routers.investigated_entities import (
    get_investigated_entity_repository,
)
from app.interface.api.routers.investigation_requests import (
    get_investigation_request_repository,
)
from app.interface.api.schemas.dossie_schema import (
    CreateDossieBody,
    DossieResponse,
    LinkEntityBody,
)

router = APIRouter(prefix="/dossies", tags=["Dossies"])


@lru_cache
def get_dossie_repository() -> DossieRepository:
    """Fornece o repositório de dossiês usado pela API.

    Mesmo padrão dos outros repositórios em memória, uma única
    instância por processo até existir um banco de dados de verdade.
    """

    return InMemoryDossieRepository()


@router.post(
    "",
    response_model=DossieResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Criar um dossiê a partir de uma solicitação",
)
def create_dossie(
    body: CreateDossieBody,
    dossie_repository: DossieRepository = Depends(get_dossie_repository),
    investigation_request_repository=Depends(get_investigation_request_repository),
) -> DossieResponse:
    use_case = CreateDossieUseCase(dossie_repository, investigation_request_repository)
    try:
        dossie = use_case.execute(
            CreateDossieInput(
                investigation_request_id=body.investigation_request_id,
                observations=body.observations,
            )
        )
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error))

    return DossieResponse.from_entity(dossie)


@router.post(
    "/{dossie_id}/entities",
    response_model=DossieResponse,
    summary="Vincular uma entidade investigada ao dossiê",
)
def link_entity_to_dossie(
    dossie_id: UUID,
    body: LinkEntityBody,
    dossie_repository: DossieRepository = Depends(get_dossie_repository),
    entity_repository=Depends(get_investigated_entity_repository),
) -> DossieResponse:
    use_case = LinkEntityToDossieUseCase(dossie_repository, entity_repository)
    try:
        dossie = use_case.execute(
            LinkEntityToDossieInput(dossie_id=dossie_id, entity_id=body.entity_id)
        )
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error))

    return DossieResponse.from_entity(dossie)


@router.get(
    "/{dossie_id}",
    response_model=DossieResponse,
    summary="Consultar um dossiê e suas entidades vinculadas",
)
def get_dossie(
    dossie_id: UUID,
    dossie_repository: DossieRepository = Depends(get_dossie_repository),
) -> DossieResponse:
    dossie = dossie_repository.find_by_id(dossie_id)
    if dossie is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dossiê não encontrado.")
    return DossieResponse.from_entity(dossie)


@router.get(
    "",
    response_model=list[DossieResponse],
    summary="Listar dossiês registrados",
)
def list_dossies(
    dossie_repository: DossieRepository = Depends(get_dossie_repository),
) -> list[DossieResponse]:
    return [DossieResponse.from_entity(dossie) for dossie in dossie_repository.list_all()]

