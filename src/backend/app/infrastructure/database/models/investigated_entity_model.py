import re
from typing import Optional

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.investigated_entity import InvestigatedEntity
from app.infrastructure.database.base import Base
from app.infrastructure.database.types import EncryptedText


def normalize_document(document: str) -> str:
    """Comparison key: letters/digits only, uppercase.

    '12.345.678/0001-90' and '12345678000190' are the same document.
    """
    normalized = re.sub(r"[^0-9A-Za-z]", "", document or "").upper()
    if not normalized:
        raise ValueError("O documento da entidade não pode ser vazio.")
    return normalized


class InvestigatedEntityModel(Base):
    __tablename__ = "investigated_entity"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(EncryptedText, nullable=False)
    type: Mapped[str] = mapped_column(String(100), nullable=False)
    document: Mapped[Optional[str]] = mapped_column(EncryptedText, nullable=True)
    # Chave única usada na checagem de duplicidade (UC22).
    document_key: Mapped[Optional[str]] = mapped_column(
        String(64), nullable=True, unique=True, index=True
    )
    address: Mapped[Optional[str]] = mapped_column(EncryptedText, nullable=True)

    def to_domain(self) -> InvestigatedEntity:
        return InvestigatedEntity(self.id, self.name, self.type, self.document, self.address)
