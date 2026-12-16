"""Persistence contract for the expense and invoice use cases."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Protocol

from app.domain.billing_strategies import BillingStrategy
from app.domain.expense import Expense
from app.domain.invoice import Invoice, PaymentStatus


@dataclass(frozen=True)
class BillingCase:
    case_id: int
    title: str
    status: str
    client_id: int


class BillingRepository(Protocol):
    def list_cases(self) -> list[BillingCase]: ...

    def get_case(self, case_id: int) -> BillingCase | None: ...

    def list_expenses(self, case_id: int) -> list[Expense]: ...

    def save_expense(self, expense: Expense) -> Expense: ...

    def get_unbilled_expenses(self, case_id: int) -> list[Expense]: ...

    def get_case_hours(self, case_id: int) -> Decimal: ...

    def issue_invoice(
        self,
        case_id: int,
        issue_date: date,
        strategy: BillingStrategy | None = None,
    ) -> Invoice: ...

    def list_client_invoices(
        self, client_id: int, status_filter: PaymentStatus | None = None
    ) -> list[Invoice]: ...

    def get_client_invoice(self, invoice_id: int, client_id: int) -> Invoice | None: ...

    def get_expense(self, expense_id: int) -> Expense | None: ...

    def delete_expense(self, expense_id: int) -> tuple[bool, str | None]: ...

    def update_invoice_status(
        self, invoice_id: int, status: PaymentStatus
    ) -> Invoice: ...

    def list_case_invoices(self, case_id: int) -> list[Invoice]: ...

    def get_invoice(self, invoice_id: int) -> Invoice | None: ...
