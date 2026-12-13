from datetime import datetime

from sqlalchemy import DateTime, LargeBinary, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class EvidenceModel(Base):
    """Evidência persistida (RF18 / UC16). Só recebe INSERT, nunca UPDATE."""

    __tablename__ = "evidences"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    dossier_id: Mapped[str] = mapped_column(String(36), index=True)
    filename: Mapped[str] = mapped_column(String(255))
    content_type: Mapped[str] = mapped_column(String(150))
    content: Mapped[bytes] = mapped_column(LargeBinary)
    checksum: Mapped[str] = mapped_column(String(64))
    uploaded_by: Mapped[str] = mapped_column(String(255))
    uploaded_at: Mapped[datetime] = mapped_column(DateTime)
    # Cadeia de custódia serializada em JSON.
    custody_log: Mapped[str] = mapped_column(Text, default="[]")


class AuditLogModel(Base):
    """Registro de acesso a uma evidência (RF12 / UC12). Só recebe INSERT."""

    __tablename__ = "evidence_audit_log"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    evidence_id: Mapped[str] = mapped_column(String(36), index=True)
    accessed_by: Mapped[str] = mapped_column(String(255))
    action: Mapped[str] = mapped_column(String(50))
    accessed_at: Mapped[datetime] = mapped_column(DateTime, index=True)
