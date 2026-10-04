"""Implementação em memória do repositório de Evidência."""

from __future__ import annotations

from uuid import UUID

from app.domain.evidence import Evidence


class EvidenceAlreadyExistsError(Exception):
    """Levantada se algo tentar salvar uma evidência com um id já usado.

    Não deveria acontecer em uso normal (cada evidência recebe um
    UUID novo na criação), mas serve como uma segunda trava contra
    sobrescrita, além da imutabilidade da própria entidade.
    """


class InMemoryEvidenceRepository:
    """Guarda as evidências num dicionário em memória do processo."""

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