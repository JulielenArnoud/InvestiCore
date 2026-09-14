"""Implementação em memória do repositório de Entidade Investigada."""

from __future__ import annotations

from uuid import UUID

from app.domain.investigated_entity import InvestigatedEntity


class InMemoryInvestigatedEntityRepository:
    """Guarda as entidades investigadas num dicionário em memória do processo."""

    def __init__(self) -> None:
        self._entities: dict[UUID, InvestigatedEntity] = {}

    def save(self, entity: InvestigatedEntity) -> None:
        self._entities[entity.id] = entity

    def find_by_id(self, entity_id: UUID) -> InvestigatedEntity | None:
        return self._entities.get(entity_id)

    def find_by_document(self, document: str) -> InvestigatedEntity | None:
        for entity in self._entities.values():
            if entity.document is not None and entity.document == document:
                return entity
        return None

    def list_all(self) -> list[InvestigatedEntity]:
        return list(self._entities.values())

