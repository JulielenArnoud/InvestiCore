from sqlalchemy import Column, Date, Integer, String
from sqlalchemy.orm import relationship

from app.infrastructure.database.models import Base


class CaseModel(Base):
    __tablename__ = "cases"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), nullable=False)
    description = Column(String(500), nullable=True)
    status = Column(String(50), nullable=False, default="ABERTO")
    opening_date = Column(Date, nullable=False)
    closing_date = Column(Date, nullable=True)
    priority = Column(String(50), nullable=False, default="MEDIA")
    secrecy_level = Column(String(50), nullable=False, default="PADRAO")

    # Vínculo com o Cliente dono do caso
    client_id = Column(Integer, nullable=False, index=True)

    # Relacionamento 1..* com Faturas
    invoices = relationship("InvoiceModel", back_populates="case")
    expenses = relationship("ExpenseModel", back_populates="case")
    # Relacionamento 1..* com Tarefas
    tasks = relationship("TaskModel", back_populates="case")
    # Relacionamento 1..* com Despesas
    expenses = relationship("ExpenseModel", back_populates="case")
