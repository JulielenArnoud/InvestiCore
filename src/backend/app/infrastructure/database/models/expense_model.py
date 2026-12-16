from sqlalchemy import Column, Date, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import relationship

from app.infrastructure.database.models import Base


class ExpenseModel(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False, index=True)
    description = Column(String(255), nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    date = Column(Date, nullable=False)
    # tipo: String (Seria melhor enumerar os tipos na camada de dominio)
    expense_type = Column(String(50), nullable=False)
    # A despesa pode existir antes de ser consolidada em uma fatura.
    invoice_id = Column(Integer, ForeignKey("invoices.id"), nullable=True, index=True)
    receipt_storage_key = Column(String(64), nullable=True, unique=True)
    receipt_filename = Column(String(255), nullable=True)
    receipt_content_type = Column(String(100), nullable=True)
    receipt_size_bytes = Column(Integer, nullable=True)
    receipt_checksum = Column(String(80), nullable=True)

    case = relationship("CaseModel", back_populates="expenses")
    invoice = relationship("InvoiceModel", back_populates="expenses")
