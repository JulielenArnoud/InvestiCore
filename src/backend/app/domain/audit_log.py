"""Audit Log domain entity (RF12 / UC12).

Every query to an evidence item generates an immutable record here. There
is no way, anywhere in the code, to edit or delete an
entry once it has been created, in accordance with RNF-LEG-07 and RNF-LEG-09.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class AuditLogEntry:
    """A record that someone queried an evidence item.

    Frozen and without any mutation method: once
    created, the record cannot be modified in memory.
    """

    evidence_id: UUID
    accessed_by: str
    action: str
    id: UUID = field(default_factory=uuid4)
    accessed_at: datetime = field(default_factory=_utc_now)

    def __post_init__(self) -> None:
        accessed_by = (self.accessed_by or "").strip()
        if not accessed_by:
            raise ValueError("É obrigatório registrar quem acessou a evidência.")
        object.__setattr__(self, "accessed_by", accessed_by)