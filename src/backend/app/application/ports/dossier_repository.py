"""Port (interface) of the Dossier repository."""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from app.domain.dossier import Dossier


class DossierRepository(Protocol):
    """Contract that any dossier repository must follow."""

    def save(self, dossier: Dossier) -> None:
        """Persists a new or updated dossier."""
        ...

    def find_by_id(self, dossier_id: UUID) -> Dossier | None:
        """Finds a dossier by id, returns None if it does not exist."""
        ...

    def list_all(self) -> list[Dossier]:
        """Lists all registered dossiers."""
        ...

