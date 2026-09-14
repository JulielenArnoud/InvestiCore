from datetime import date
from typing import List
from pydantic import BaseModel, ConfigDict
from app.domain.invoice import PaymentStatus


class ExpenseItemDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    description: str
    amount: float
    date: date
    expense_type: str


class InvoiceSummaryDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    case_id: int
    total_value: float
    issue_date: date
    payment_status: PaymentStatus


class InvoiceDetailDTO(InvoiceSummaryDTO):
    expenses: List[ExpenseItemDTO] = []
