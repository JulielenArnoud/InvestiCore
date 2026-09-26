"""Caso de uso de criação e atualização de Entidade Investigada (RF22 / UC22)."""

from __future__ import annotations

from dataclasses import dataclass

from app.application.ports.investigated_entity_repository import (
    InvestigatedEntityRepository,
)
from app.domain.investigated_entity import InvestigatedEntity, InvestigatedEntityType


class DuplicateInvestigatedEntityError(Exception):
    """Levantada quando já existe uma entidade com o mesmo documento."""

    def __init__(self, existing_entity: InvestigatedEntity) -> None:
        self.existing_entity = existing_entity
        super().__init__(
            f"Já existe uma entidade cadastrada com o documento "
            f"'{existing_entity.document}'."
        )


@dataclass
class CreateInvestigatedEntityInput:
    """Dados para cadastrar uma nova entidade investigada."""

    name: str
    entity_type: InvestigatedEntityType
    document: str | None = None
    address: str | None = None


@dataclass
class UpdateInvestigatedEntityInput:
    """Dados para editar uma entidade investigada já existente."""

    entity_id: int
    name: str
    document: str | None = None
    address: str | None = None


class CreateOrUpdateInvestigatedEntityUseCase:
    """Cadastra uma nova entidade investigada ou edita uma existente."""

    def __init__(self, repository: InvestigatedEntityRepository) -> None:
        self._repository = repository

    def create(self, input_data: CreateInvestigatedEntityInput) -> InvestigatedEntity:
        document = (input_data.document or "").strip() or None

        if document is not None:
            existing = self._repository.find_by_document(document)
            if existing is not None:
                raise DuplicateInvestigatedEntityError(existing)

        entity = InvestigatedEntity(
            name=input_data.name,
            entity_type=input_data.entity_type,
            document=document,
            address=input_data.address,
        )
        return self._repository.save(entity)

    def update(self, input_data: UpdateInvestigatedEntityInput) -> InvestigatedEntity:
        entity = self._repository.find_by_id(input_data.entity_id)
        if entity is None:
            raise ValueError("Entidade investigada não encontrada.")

        document = (input_data.document or "").strip() or None
        if document is not None:
            existing = self._repository.find_by_document(document)
            if existing is not None and existing.id != entity.id:
                raise DuplicateInvestigatedEntityError(existing)

        entity.update_details(
            name=input_data.name,
            document=document,
            address=input_data.address,
        )
        return self._repository.save(entity)