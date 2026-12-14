from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class DossierModel(Base):
    """Dossiê persistido (RF03 / UC03)."""

    __tablename__ = "dossiers"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    investigation_request_id: Mapped[str] = mapped_column(String(36), index=True)
    registration_number: Mapped[str] = mapped_column(String(20), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime)
    observations: Mapped[str] = mapped_column(Text, default="")
    # IDs das entidades investigadas vinculadas, separados por vírgula.
    linked_entity_ids: Mapped[str] = mapped_column(Text, default="")
    case_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("cases.id"), nullable=True, index=True
    )
