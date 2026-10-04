"""Porta (interface) do repositório de Evidência."""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from app.domain.evidence import Evidence


class EvidenceRepository(Protocol):
    """Contrato que qualquer repositório de evidência deve seguir.

    Repare que não existe método de atualização, só save (para criar)
    e leituras. Isso é proposital: uma evidência, depois de salva,
    nunca deve ser sobrescrita.
    """

    def save(self, evidence: Evidence) -> None:
        """Persiste uma evidência nova. Nunca sobrescreve uma existente."""
        ...

    def find_by_id(self, evidence_id: UUID) -> Evidence | None:
        """Busca uma evidência pelo id, retorna None se não existir."""
        ...

    def list_by_dossier(self, dossier_id: UUID) -> list[Evidence]:
        """Lista as evidências vinculadas a um dossiê."""
        ...

    def list_all(self) -> list[Evidence]:
        """Lista todas as evidências registradas."""
        ...