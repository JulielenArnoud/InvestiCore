from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship

from app.infrastructure.database.models import Base
from app.domain.invoice import PaymentStatus


class InvoiceModel(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    total_value = Column(Float, nullable=False)
    issue_date = Column(Date, nullable=False)
    # statusPagamento: Enumerador de "PaymentStatus"
    payment_status = Column(SQLEnum(PaymentStatus), nullable=False, default=PaymentStatus.PENDING)
    # Chave estrangeira para o Caso (Relacionamento 0..* com Caso)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)
    # Relacionamento com o Caso
    case = relationship("CaseModel", back_populates="invoices")
    # Agregação com Despesas (1..*)
    expenses = relationship("ExpenseModel", back_populates="invoice")