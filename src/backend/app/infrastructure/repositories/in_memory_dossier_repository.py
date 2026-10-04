"""Implementação em memória do repositório de Dossiê."""

from __future__ import annotations

from uuid import UUID

from app.domain.dossier import Dossier


class InMemoryDossierRepository:
    """Guarda os dossiês num dicionário em memória do processo."""

    def __init__(self) -> None:
        self._dossiers: dict[UUID, Dossier] = {}

    def save(self, dossier: Dossier) -> None:
        self._dossiers[dossier.id] = dossier

    def find_by_id(self, dossier_id: UUID) -> Dossier | None:
        return self._dossiers.get(dossier_id)

    def list_all(self) -> list[Dossier]:
        return list(self._dossiers.values())

