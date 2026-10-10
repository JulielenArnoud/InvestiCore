"""In-memory implementation of the Evidence repository."""

from __future__ import annotations

from uuid import UUID

from app.domain.evidence import Evidence


class EvidenceAlreadyExistsError(Exception):
    """Raised if something tries to save an evidence item with an id already in use.

    It should not happen in normal use (each evidence item receives a
    new UUID at creation), but it serves as a second safeguard against
    overwriting, in addition to the immutability of the entity itself.
    """


class InMemoryEvidenceRepository:
    """Stores the evidence items in an in-memory dictionary of the process."""

    def __init__(self) -> None:
        self._evidences: dict[UUID, Evidence] = {}

    def save(self, evidence: Evidence) -> None:
        if evidence.id in self._evidences:
            raise EvidenceAlreadyExistsError(
                "Uma evidência com esse id já existe e não pode ser sobrescrita."
            )
        self._evidences[evidence.id] = evidence

    def find_by_id(self, evidence_id: UUID) -> Evidence | None:
        return self._evidences.get(evidence_id)

    def list_by_dossier(self, dossier_id: UUID) -> list[Evidence]:
        return [e for e in self._evidences.values() if e.dossier_id == dossier_id]

    def list_all(self) -> list[Evidence]:
        return list(self._evidences.values())