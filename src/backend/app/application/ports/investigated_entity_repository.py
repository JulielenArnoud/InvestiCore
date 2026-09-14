"""Porta (interface) do repositório de Entidade Investigada."""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from app.domain.investigated_entity import InvestigatedEntity


class InvestigatedEntityRepository(Protocol):
    """Contrato que qualquer repositório de entidade investigada deve seguir."""

    def save(self, entity: InvestigatedEntity) -> None:
        """Persiste uma entidade nova ou atualizada."""
        ...

    def find_by_id(self, entity_id: UUID) -> InvestigatedEntity | None:
        """Busca uma entidade pelo id, retorna None se não existir."""
        ...

    def find_by_document(self, document: str) -> InvestigatedEntity | None:
        """Busca uma entidade pelo documento, usado na checagem de duplicidade."""
        ...

    def list_all(self) -> list[InvestigatedEntity]:
        """Lista todas as entidades cadastradas."""
        ...

