import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field
from app.domain.invoice import PaymentStatus


class ExpenseItemDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    description: str
    amount: float
    date: datetime.date
    expense_type: str


class InvoiceSummaryDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    case_id: int
    total_value: float
    issue_date: datetime.date
    payment_status: PaymentStatus


class InvoiceDetailDTO(InvoiceSummaryDTO):
    expenses: List[ExpenseItemDTO] = []


class CaseBillingPreviewDTO(BaseModel):
    """
    Prévia financeira do caso para geração de fatura (UC04).
    """
    case_id: int
    case_title: str
    client_id: int
    unbilled_expenses: List[ExpenseItemDTO] = []
    total_expenses_amount: float
    total_field_hours: float
    suggested_hourly_rate: float = 100.0  # R$ 100/h
    calculated_total: float


class GenerateInvoiceDTO(BaseModel):
    """
    Parâmetros para geração da fatura de um caso pelo Back-Office Analyst (UC04 / Issue #29).
    """
    case_id: int = Field(..., description="ID do caso a ser faturado")
    issue_date: Optional[datetime.date] = Field(default_factory=datetime.date.today, description="Data de emissão")
    custom_amount: Optional[float] = Field(None, gt=0, description="Ajuste manual de valor da fatura (Cenário Alternativo UC04)")
    hourly_rate: Optional[float] = Field(100.0, ge=0, description="Valor cobrado por hora trabalhada")
