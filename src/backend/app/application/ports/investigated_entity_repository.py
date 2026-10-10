"""Persistence port for Investigated Entities (RF22 / UC22)."""

from __future__ import annotations

from typing import Protocol

from app.domain.investigated_entity import InvestigatedEntity


class InvestigatedEntityRepository(Protocol):
    """Contract that investigated entity repositories must follow."""

    def save(self, entity: InvestigatedEntity) -> InvestigatedEntity:
        """Persists the entity and returns its assigned integer ID."""
        ...

    def find_by_id(self, entity_id: int) -> InvestigatedEntity | None:
        """Finds an entity by its integer ID."""
        ...

    def find_by_document(self, document: str) -> InvestigatedEntity | None:
        """Searches by document to check for duplicates."""
        ...

    def list_all(self) -> list[InvestigatedEntity]:
        """Lists the investigated entities."""
        ...