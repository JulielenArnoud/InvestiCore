"""Port (interface) of the Evidence repository."""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from app.domain.evidence import Evidence


class EvidenceRepository(Protocol):
    """Contract that any evidence repository must follow.

    Note that there is no update method, only save (to create)
    and reads. This is intentional: an evidence item, once saved,
    must never be overwritten.
    """

    def save(self, evidence: Evidence) -> None:
        """Persists a new evidence item. Never overwrites an existing one."""
        ...

    def find_by_id(self, evidence_id: UUID) -> Evidence | None:
        """Finds an evidence item by id, returns None if it does not exist."""
        ...

    def list_by_dossier(self, dossier_id: UUID) -> list[Evidence]:
        """Lists the evidence items linked to a dossier."""
        ...

    def list_all(self) -> list[Evidence]:
        """Lists all registered evidence items."""
        ...