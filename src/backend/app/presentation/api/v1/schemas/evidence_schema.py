"""Schemas Pydantic usados pelas rotas de evidência."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from app.domain.audit_log import AuditLogEntry
from app.domain.evidence import Evidence


class EvidenceResponse(BaseModel):
    """Formato de resposta com os metadados da evidência.

    Não inclui o conteúdo binário do arquivo, isso só é entregue pelo
    endpoint de download.
    """

    id: UUID
    dossier_id: UUID
    filename: str
    content_type: str
    size: int
    checksum: str
    uploaded_by: str
    uploaded_at: datetime

    @classmethod
    def from_entity(cls, evidence: Evidence) -> "EvidenceResponse":
        return cls(
            id=evidence.id,
            dossier_id=evidence.dossier_id,
            filename=evidence.filename,
            content_type=evidence.content_type,
            size=len(evidence.content),
            checksum=evidence.checksum,
            uploaded_by=evidence.uploaded_by,
            uploaded_at=evidence.uploaded_at,
        )


class AuditLogEntryResponse(BaseModel):
    """Formato de resposta de um registro da trilha de auditoria."""

    id: UUID
    evidence_id: UUID
    accessed_by: str
    action: str
    accessed_at: datetime

    @classmethod
    def from_entity(cls, entry: AuditLogEntry) -> "AuditLogEntryResponse":
        return cls(
            id=entry.id,
            evidence_id=entry.evidence_id,
            accessed_by=entry.accessed_by,
            action=entry.action,
            accessed_at=entry.accessed_at,
        )