import re
from datetime import date
from typing import Optional

from sqlalchemy import Column, Date, Float, ForeignKey, Integer, String, Table, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from app.domain.dossier import Dossier
from app.domain.investigated_entity import InvestigatedEntity


class Base(DeclarativeBase):
    pass


def normalize_document(document: str) -> str:
    """Chave de comparação: só letras/números, maiúsculas.

    '12.345.678/0001-90' e '12345678000190' são o mesmo documento.
    """
    normalized = re.sub(r"[^0-9A-Za-z]", "", document or "").upper()
    if not normalized:
        raise ValueError("O documento da entidade não pode ser vazio.")
    return normalized


# Tabela de associação N:N. A PK composta impede vínculos repetidos e o
# ON DELETE CASCADE remove só a linha do vínculo, nunca a entidade.
dossier_entity_link = Table(
    "dossier_entity_link",
    Base.metadata,
    Column("dossier_id", ForeignKey("dossier.id", ondelete="CASCADE"), primary_key=True),
    Column("entity_id", ForeignKey("investigated_entity.id", ondelete="CASCADE"), primary_key=True),
)


class DossierModel(Base):
    __tablename__ = "dossier"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    registration_number: Mapped[float] = mapped_column(Float, nullable=False)
    creation_date: Mapped[date] = mapped_column(Date, nullable=False)
    observations: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    entities: Mapped[list["InvestigatedEntityModel"]] = relationship(
        secondary=dossier_entity_link, back_populates="dossiers", order_by="InvestigatedEntityModel.id"
    )

    def to_domain(self) -> Dossier:
        return Dossier(self.id, self.registration_number, self.creation_date, self.observations)


class InvestigatedEntityModel(Base):
    __tablename__ = "investigated_entity"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    type: Mapped[str] = mapped_column(String(100), nullable=False)
    document: Mapped[str] = mapped_column(String(50), nullable=False)
    # Chave única usada na checagem de duplicidade (UC22).
    document_key: Mapped[str] = mapped_column(String(50), nullable=False, unique=True, index=True)
    address: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    dossiers: Mapped[list[DossierModel]] = relationship(
        secondary=dossier_entity_link, back_populates="entities"
    )

    def to_domain(self) -> InvestigatedEntity:
        return InvestigatedEntity(self.id, self.name, self.type, self.document, self.address)
