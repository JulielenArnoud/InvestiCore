"""Implementação em memória do repositório de Dossiê."""

from __future__ import annotations

from uuid import UUID

from app.domain.dossie import Dossie


class InMemoryDossieRepository:
    """Guarda os dossiês num dicionário em memória do processo."""

    def __init__(self) -> None:
        self._dossies: dict[UUID, Dossie] = {}

    def save(self, dossie: Dossie) -> None:
        self._dossies[dossie.id] = dossie

    def find_by_id(self, dossie_id: UUID) -> Dossie | None:
        return self._dossies.get(dossie_id)

    def list_all(self) -> list[Dossie]:
        return list(self._dossies.values())

