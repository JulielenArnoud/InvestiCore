"""Porta de persistência de Entidades Investigadas (RF22 / UC22)."""

from __future__ import annotations

from typing import Protocol

from app.domain.investigated_entity import InvestigatedEntity


class InvestigatedEntityRepository(Protocol):
    """Contrato que os repositórios de entidades investigadas devem seguir."""

    def save(self, entity: InvestigatedEntity) -> InvestigatedEntity:
        """Persiste a entidade e retorna seu ID inteiro atribuído."""
        ...

    def find_by_id(self, entity_id: int) -> InvestigatedEntity | None:
        """Busca uma entidade pelo ID inteiro."""
        ...

    def find_by_document(self, document: str) -> InvestigatedEntity | None:
        """Busca por documento para verificar duplicidade."""
        ...

    def list_all(self) -> list[InvestigatedEntity]:
        """Lista as entidades investigadas."""
        ...