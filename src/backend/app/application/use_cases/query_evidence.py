"""Caso de uso: Query Evidence (RF12 / UC12)."""

from __future__ import annotations

from uuid import UUID

from app.application.ports.audit_log_repository import AuditLogRepository
from app.application.ports.evidence_repository import EvidenceRepository
from app.domain.audit_log import AuditLogEntry
from app.domain.evidence import Evidence


class QueryEvidenceUseCase:
    """Consulta evidências e registra um log de auditoria a cada acesso.

    Toda consulta, seja de uma evidência específica ou da lista de um
    dossiê, passa por aqui, garantindo que nenhum acesso fique sem
    registro (critério de aceite do UC12).
    """

    def __init__(
        self,
        evidence_repository: EvidenceRepository,
        audit_log_repository: AuditLogRepository,
    ) -> None:
        self._evidence_repository = evidence_repository
        self._audit_log_repository = audit_log_repository

    def get_evidence(self, evidence_id: UUID, accessed_by: str, action: str = "viewed") -> Evidence:
        evidence = self._evidence_repository.find_by_id(evidence_id)
        if evidence is None:
            raise ValueError("Evidência não encontrada.")

        self._audit_log_repository.append(
            AuditLogEntry(evidence_id=evidence.id, accessed_by=accessed_by, action=action)
        )
        return evidence

    def list_evidences(self, dossier_id: UUID, accessed_by: str) -> list[Evidence]:
        evidences = self._evidence_repository.list_by_dossier(dossier_id)
        for evidence in evidences:
            self._audit_log_repository.append(
                AuditLogEntry(evidence_id=evidence.id, accessed_by=accessed_by, action="listed")
            )
        return evidences