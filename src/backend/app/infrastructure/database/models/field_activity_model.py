from sqlalchemy import Column, Integer, String, Date, Time, Float, ForeignKey, Text
from sqlalchemy.orm import relationship

from app.infrastructure.database.models import Base


class FieldActivityModel(Base):
    """
    Modelo ORM para persistência de Atividades de Campo registradas pelo Investigador (UC10).
    """
    __tablename__ = "field_activities"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False, index=True)
    investigator_id = Column(Integer, nullable=False, index=True)
    
    description = Column(String(500), nullable=False)
    activity_date = Column(Date, nullable=False, index=True)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    hours_spent = Column(Float, nullable=False)
    notes = Column(Text, nullable=True, default="")
    location = Column(String(255), nullable=True, default="")

    # Relacionamento com a Tarefa
    task = relationship("TaskModel", back_populates="field_activities")
