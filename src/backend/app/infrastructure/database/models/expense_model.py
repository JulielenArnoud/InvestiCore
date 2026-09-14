from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey
from sqlalchemy.orm import relationship

from app.infrastructure.database.models import Base


class ExpenseModel(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    description = Column(String(255), nullable=False)
    amount = Column(Float, nullable=False)
    date = Column(Date, nullable=False)
    # tipo: String (Seria melhor enumerar os tipos na camada de dominio)
    expense_type = Column(String(50), nullable=False)
    # Chave estrangeira para a Fatura
    invoice_id = Column(Integer, ForeignKey("invoices.id"), nullable=False)
    # Relacionamento com a Fatura
    invoice = relationship("InvoiceModel", back_populates="expenses")
