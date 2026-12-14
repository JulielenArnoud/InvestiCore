from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.domain.billing_strategies import TipoCobranca


class BillingCaseResponse(BaseModel):
    id: int
    title: str
    status: str


class ExpenseCreateRequest(BaseModel):
    case_id: int
    description: str = Field(min_length=1, max_length=255)
    amount: Decimal
    expense_date: date
    expense_type: str = Field(min_length=1, max_length=50)


class ExpenseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    case_id: int
    description: str
    amount: Decimal
    date: date
    expense_type: str
    invoice_id: int | None
    receipt_filename: str | None = None


class BillingPreviewResponse(BaseModel):
    case_id: int
    expenses: list[ExpenseResponse]
    expense_total: Decimal
    informational_hours: Decimal
    billing_type: TipoCobranca = TipoCobranca.INTEGRAL
    billing_total: Decimal


class InvoiceIssueRequest(BaseModel):
    case_id: int
    billing_type: TipoCobranca = TipoCobranca.INTEGRAL


class InvoiceResponse(BaseModel):
    id: int
    case_id: int
    total_value: Decimal
    issue_date: date
    payment_status: str
    informational_hours: Decimal = Decimal("0.00")
    expenses: list[ExpenseResponse] = []


class InvoiceStatusUpdateRequest(BaseModel):
    payment_status: str = Field(pattern="^(PENDING|PAID|CANCELLED|OVERDUE)$")
