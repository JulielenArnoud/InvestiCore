"""Porta (interface) do repositório de Dossiê."""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from app.domain.dossier import Dossier


class DossierRepository(Protocol):
    """Contrato que qualquer repositório de dossiê deve seguir."""

    def save(self, dossier: Dossier) -> None:
        """Persiste um dossiê novo ou atualizado."""
        ...

    def find_by_id(self, dossier_id: UUID) -> Dossier | None:
        """Busca um dossiê pelo id, retorna None se não existir."""
        ...

    def list_all(self) -> list[Dossier]:
        """Lista todos os dossiês registrados."""
        ...

