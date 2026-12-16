"""SQLAlchemy implementations of the Evidence and Audit Log repositories.

Os dois só inserem e leem: não existe atualização nem remoção, como exigem os
ports (a evidência original nunca é sobrescrita e o log de auditoria é imutável).
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.audit_log import AuditLogEntry
from app.domain.evidence import CustodyLogEntry, Evidence
from app.infrastructure.database.models.evidence_model import AuditLogModel, EvidenceModel
from app.infrastructure.repositories.in_memory_evidence_repository import (
    EvidenceAlreadyExistsError,
)


def _as_utc(value: datetime) -> datetime:
    return value if value.tzinfo is not None else value.replace(tzinfo=timezone.utc)


def _evidence_to_domain(model: EvidenceModel) -> Evidence:
    custody = tuple(
        CustodyLogEntry(
            action=item["action"],
            performed_by=item["performed_by"],
            timestamp=_as_utc(datetime.fromisoformat(item["timestamp"])),
        )
        for item in json.loads(model.custody_log or "[]")
    )
    return Evidence(
        dossier_id=UUID(model.dossier_id),
        filename=model.filename,
        content_type=model.content_type,
        content=model.content,
        uploaded_by=model.uploaded_by,
        id=UUID(model.id),
        uploaded_at=_as_utc(model.uploaded_at),
        custody_log=custody,
    )


class SqlAlchemyEvidenceRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, evidence: Evidence) -> None:
        if self._session.get(EvidenceModel, str(evidence.id)) is not None:
            raise EvidenceAlreadyExistsError(
                "Uma evidência com esse id já existe e não pode ser sobrescrita."
            )
        self._session.add(
            EvidenceModel(
                id=str(evidence.id),
                dossier_id=str(evidence.dossier_id),
                filename=evidence.filename,
                content_type=evidence.content_type,
                content=evidence.content,
                checksum=evidence.checksum,
                uploaded_by=evidence.uploaded_by,
                uploaded_at=evidence.uploaded_at,
                custody_log=json.dumps(
                    [
                        {
                            "action": entry.action,
                            "performed_by": entry.performed_by,
                            "timestamp": entry.timestamp.isoformat(),
                        }
                        for entry in evidence.custody_log
                    ]
                ),
            )
        )
        self._session.commit()

    def find_by_id(self, evidence_id: UUID) -> Evidence | None:
        model = self._session.get(EvidenceModel, str(evidence_id))
        return _evidence_to_domain(model) if model is not None else None

    def list_by_dossier(self, dossier_id: UUID) -> list[Evidence]:
        models = self._session.scalars(
            select(EvidenceModel)
            .where(EvidenceModel.dossier_id == str(dossier_id))
            .order_by(EvidenceModel.uploaded_at)
        )
        return [_evidence_to_domain(model) for model in models]

    def list_all(self) -> list[Evidence]:
        models = self._session.scalars(select(EvidenceModel).order_by(EvidenceModel.uploaded_at))
        return [_evidence_to_domain(model) for model in models]


class SqlAlchemyAuditLogRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def append(self, entry: AuditLogEntry) -> None:
        self._session.add(
            AuditLogModel(
                id=str(entry.id),
                evidence_id=str(entry.evidence_id),
                accessed_by=entry.accessed_by,
                action=entry.action,
                accessed_at=entry.accessed_at,
            )
        )
        self._session.commit()

    def list_by_evidence(self, evidence_id: UUID) -> list[AuditLogEntry]:
        models = self._session.scalars(
            select(AuditLogModel)
            .where(AuditLogModel.evidence_id == str(evidence_id))
            .order_by(AuditLogModel.accessed_at)
        )
        return [
            AuditLogEntry(
                evidence_id=UUID(model.evidence_id),
                accessed_by=model.accessed_by,
                action=model.action,
                id=UUID(model.id),
                accessed_at=_as_utc(model.accessed_at),
            )
            for model in models
        ]
