from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey
from sqlalchemy.orm import relationship

from app.infrastructure.database.models import Base


class ExpenseModel(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    description = Column(String(255), nullable=False)
    amount = Column(Float, nullable=False)
    date = Column(Date, nullable=False)
    expense_type = Column(String(50), nullable=False, default="OUTROS")
    receipt_url = Column(String(500), nullable=True)

    # Chave estrangeira para o Caso (despesa vinculada diretamente ao caso)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=True, index=True)
    # Chave estrangeira para a Fatura (quando consolidada na fatura)
    invoice_id = Column(Integer, ForeignKey("invoices.id"), nullable=True, index=True)

    # Relacionamentos
    case = relationship("CaseModel", back_populates="expenses")
    invoice = relationship("InvoiceModel", back_populates="expenses")
