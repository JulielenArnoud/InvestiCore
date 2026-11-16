from sqlalchemy import Column, Integer, String, Date, ForeignKey
from sqlalchemy.orm import relationship

from app.infrastructure.database.models import Base


class TaskModel(Base):
    """
    ORM model for persisting Tasks in the database.
    """
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    description = Column(String(500), nullable=False)
    title = Column(String(200), nullable=True)
    dossier_id = Column(String(36), nullable=True, index=True)
    status = Column(String(50), nullable=False, default="Pendente")
    deadline = Column(Date, nullable=False)
    priority = Column(String(50), nullable=False, default="Média")
    
    # Identificador do caso e do investigador responsável
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=True, index=True)
    assigned_investigator_id = Column(Integer, nullable=True, index=True)

    # Relacionamentos
    case = relationship("CaseModel", back_populates="tasks")
    field_activities = relationship("FieldActivityModel", back_populates="task", cascade="all, delete-orphan")
    diligence_report = relationship(
        "DiligenceReportModel", back_populates="task", uselist=False,
        cascade="all, delete-orphan",
    )
