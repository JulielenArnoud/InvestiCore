"""Port (interface) of the Audit Log repository.

Note that the contract only has append and reads. There is no update
or delete here on purpose: no implementation that follows this
port can offer editing or removal of an already created log.
"""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from app.domain.audit_log import AuditLogEntry


class AuditLogRepository(Protocol):
    def append(self, entry: AuditLogEntry) -> None:
        """Adds a new access record. There is no removal operation."""
        ...

    def list_by_evidence(self, evidence_id: UUID) -> list[AuditLogEntry]:
        """Lists the accesses recorded for an evidence item, in chronological order."""
        ...