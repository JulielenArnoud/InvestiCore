"""Implementação em memória do repositório de Entidade Investigada."""

from app.domain.investigated_entity import InvestigatedEntity


class InMemoryInvestigatedEntityRepository:
    """Guarda entidades investigadas num dicionário em memória."""

    def __init__(self) -> None:
        self._entities: dict[int, InvestigatedEntity] = {}
        self._next_entity_id = 1

    def save(self, entity: InvestigatedEntity) -> InvestigatedEntity:
        if entity.id is None:
            while self._next_entity_id in self._entities:
                self._next_entity_id += 1

            entity.id = self._next_entity_id
            self._next_entity_id += 1

        self._entities[entity.id] = entity
        return entity

    def find_by_id(self, entity_id: int) -> InvestigatedEntity | None:
        return self._entities.get(entity_id)

    def find_by_document(self, document: str) -> InvestigatedEntity | None:
        normalized_document = (document or "").strip()
        if not normalized_document:
            return None

        for entity in self._entities.values():
            if entity.document == normalized_document:
                return entity

        return None

    def list_all(self) -> list[InvestigatedEntity]:
        return list(self._entities.values())