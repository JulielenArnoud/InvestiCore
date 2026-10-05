"""Schemas Pydantic usados pelas rotas de entidade investigada."""

from __future__ import annotations

from pydantic import BaseModel, Field

from app.domain.investigated_entity import (
    InvestigatedEntity,
    InvestigatedEntityType,
)


class CreateInvestigatedEntityBody(BaseModel):
    """Corpo esperado no POST /investigated-entities."""

    name: str = Field(
        min_length=1,
        description="Nome da pessoa, organização, veículo etc.",
    )
    entity_type: InvestigatedEntityType = Field(
        description="Tipo da entidade investigada."
    )
    document: str | None = Field(
        default=None,
        description="Documento (CPF, CNPJ, placa etc.), usado na checagem de duplicidade.",
    )
    address: str | None = Field(
        default=None,
        description="Endereço, opcional.",
    )


class UpdateInvestigatedEntityBody(BaseModel):
    """Corpo esperado no PUT /investigated-entities/{entity_id}."""

    name: str = Field(min_length=1)
    document: str | None = None
    address: str | None = None


class InvestigatedEntityResponse(BaseModel):
    """Formato de resposta com os dados da entidade investigada."""

    id: int
    name: str
    entity_type: InvestigatedEntityType
    document: str | None
    address: str | None

    @classmethod
    def from_entity(
        cls,
        entity: InvestigatedEntity,
    ) -> "InvestigatedEntityResponse":
        return cls(
            id=entity.id,
            name=entity.name,
            entity_type=entity.entity_type,
            document=entity.document,
            address=entity.address,
        )


class DuplicateEntityErrorResponse(BaseModel):
    """Formato de resposta quando uma possível duplicidade é encontrada."""

    detail: str
    existing_entity: InvestigatedEntityResponse