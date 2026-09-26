"""Porta (interface) do repositório de Dossiê."""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from app.domain.dossie import Dossie


class DossieRepository(Protocol):
    """Contrato que qualquer repositório de dossiê deve seguir."""

    def save(self, dossie: Dossie) -> None:
        """Persiste um dossiê novo ou atualizado."""
        ...

    def find_by_id(self, dossie_id: UUID) -> Dossie | None:
        """Busca um dossiê pelo id, retorna None se não existir."""
        ...

    def list_all(self) -> list[Dossie]:
        """Lista todos os dossiês registrados."""
        ...

