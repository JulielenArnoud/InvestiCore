"""Implementação em memória do repositório de Log de Auditoria.

Deliberadamente não expõe nenhum método que remova ou altere uma
entrada, só append() e leituras.
"""

from __future__ import annotations

from uuid import UUID

from app.domain.audit_log import AuditLogEntry


class InMemoryAuditLogRepository:
    def __init__(self) -> None:
        self._entries: list[AuditLogEntry] = []

    def append(self, entry: AuditLogEntry) -> None:
        self._entries.append(entry)

    def list_by_evidence(self, evidence_id: UUID) -> list[AuditLogEntry]:
        return [entry for entry in self._entries if entry.evidence_id == evidence_id]

    def list_all(self) -> list[AuditLogEntry]:
        return list(self._entries)