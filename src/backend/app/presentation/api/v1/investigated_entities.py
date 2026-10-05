"""Rotas HTTP de Entidade Investigada (RF22 / UC22)."""

from __future__ import annotations

from functools import lru_cache

from fastapi import APIRouter, Depends, HTTPException, status

from app.application.ports.investigated_entity_repository import (
    InvestigatedEntityRepository,
)
from app.application.use_cases.manage_investigated_entity import (
    CreateInvestigatedEntityInput,
    CreateOrUpdateInvestigatedEntityUseCase,
    DuplicateInvestigatedEntityError,
    UpdateInvestigatedEntityInput,
)
from app.auth.dependencies import require_role
from app.domain.roles import Role
from app.infrastructure.repositories.in_memory_investigated_entity_repository import (
    InMemoryInvestigatedEntityRepository,
)
from app.presentation.api.v1.schemas.investigated_entity_schema import (
    CreateInvestigatedEntityBody,
    InvestigatedEntityResponse,
    UpdateInvestigatedEntityBody,
)

router = APIRouter(
    prefix="/investigated-entities",
    tags=["Investigated Entities"],
)


@lru_cache
def get_investigated_entity_repository() -> InvestigatedEntityRepository:
    """Fornece o repositório de entidades em memória para a API."""

    return InMemoryInvestigatedEntityRepository()


def get_manage_investigated_entity_use_case(
    repository: InvestigatedEntityRepository = Depends(
        get_investigated_entity_repository
    ),
) -> CreateOrUpdateInvestigatedEntityUseCase:
    return CreateOrUpdateInvestigatedEntityUseCase(repository)


@router.post(
    "",
    dependencies=[Depends(require_role(Role.BACKOFFICE_ANALYST))],
    response_model=InvestigatedEntityResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Cadastrar uma entidade investigada",
)
def create_investigated_entity(
    body: CreateInvestigatedEntityBody,
    use_case: CreateOrUpdateInvestigatedEntityUseCase = Depends(
        get_manage_investigated_entity_use_case
    ),
) -> InvestigatedEntityResponse:
    try:
        entity = use_case.create(
            CreateInvestigatedEntityInput(
                name=body.name,
                entity_type=body.entity_type,
                document=body.document,
                address=body.address,
            )
        )
    except DuplicateInvestigatedEntityError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "detail": str(error),
                "existing_entity": InvestigatedEntityResponse.from_entity(
                    error.existing_entity
                ).model_dump(mode="json"),
            },
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    return InvestigatedEntityResponse.from_entity(entity)


@router.put(
    "/{entity_id}",
    dependencies=[Depends(require_role(Role.BACKOFFICE_ANALYST))],
    response_model=InvestigatedEntityResponse,
    summary="Editar uma entidade investigada",
)
def update_investigated_entity(
    entity_id: int,
    body: UpdateInvestigatedEntityBody,
    use_case: CreateOrUpdateInvestigatedEntityUseCase = Depends(
        get_manage_investigated_entity_use_case
    ),
) -> InvestigatedEntityResponse:
    try:
        entity = use_case.update(
            UpdateInvestigatedEntityInput(
                entity_id=entity_id,
                name=body.name,
                document=body.document,
                address=body.address,
            )
        )
    except DuplicateInvestigatedEntityError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "detail": str(error),
                "existing_entity": InvestigatedEntityResponse.from_entity(
                    error.existing_entity
                ).model_dump(mode="json"),
            },
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    return InvestigatedEntityResponse.from_entity(entity)


@router.get(
    "",
    dependencies=[Depends(require_role(Role.BACKOFFICE_ANALYST))],
    response_model=list[InvestigatedEntityResponse],
    summary="Listar entidades investigadas cadastradas",
)
def list_investigated_entities(
    repository: InvestigatedEntityRepository = Depends(
        get_investigated_entity_repository
    ),
) -> list[InvestigatedEntityResponse]:
    return [
        InvestigatedEntityResponse.from_entity(entity)
        for entity in repository.list_all()
    ]