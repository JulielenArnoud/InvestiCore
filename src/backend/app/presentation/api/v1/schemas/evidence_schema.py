"""Pydantic schemas used by the evidence routes."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from app.domain.audit_log import AuditLogEntry
from app.domain.evidence import Evidence


class EvidenceResponse(BaseModel):
    """Response format with the evidence metadata.

    Does not include the binary content of the file; that is only delivered by the
    download endpoint.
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
    """Response format of an audit trail record."""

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