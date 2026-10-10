"""In-memory implementation of the Dossier repository."""

from __future__ import annotations

from uuid import UUID

from app.domain.dossier import Dossier


class InMemoryDossierRepository:
    """Stores the dossiers in an in-memory dictionary of the process."""

    def __init__(self) -> None:
        self._dossiers: dict[UUID, Dossier] = {}

    def save(self, dossier: Dossier) -> None:
        self._dossiers[dossier.id] = dossier

    def find_by_id(self, dossier_id: UUID) -> Dossier | None:
        return self._dossiers.get(dossier_id)

    def list_all(self) -> list[Dossier]:
        return list(self._dossiers.values())

