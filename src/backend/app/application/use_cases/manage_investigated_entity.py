"""Use case for creating and updating an Investigated Entity (RF22 / UC22)."""

from __future__ import annotations

from dataclasses import dataclass

from app.application.ports.investigated_entity_repository import (
    InvestigatedEntityRepository,
)
from app.domain.investigated_entity import InvestigatedEntity, InvestigatedEntityType


class DuplicateInvestigatedEntityError(Exception):
    """Raised when an entity with the same document already exists."""

    def __init__(self, existing_entity: InvestigatedEntity) -> None:
        self.existing_entity = existing_entity
        super().__init__(
            f"Já existe uma entidade cadastrada com o documento "
            f"'{existing_entity.document}'."
        )


def _ensure_name_has_letters(name: str) -> None:
    name = (name or "").strip()
    if name and not any(char.isalpha() for char in name):
        raise ValueError("O nome da entidade deve conter letras, não apenas números.")


@dataclass
class CreateInvestigatedEntityInput:
    """Data to register a new investigated entity."""

    name: str
    entity_type: InvestigatedEntityType
    document: str | None = None
    address: str | None = None


@dataclass
class UpdateInvestigatedEntityInput:
    """Data to edit an existing investigated entity."""

    entity_id: int
    name: str
    document: str | None = None
    address: str | None = None


class CreateOrUpdateInvestigatedEntityUseCase:
    """Registers a new investigated entity or edits an existing one."""

    def __init__(self, repository: InvestigatedEntityRepository) -> None:
        self._repository = repository

    def create(self, input_data: CreateInvestigatedEntityInput) -> InvestigatedEntity:
        _ensure_name_has_letters(input_data.name)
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
        _ensure_name_has_letters(input_data.name)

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