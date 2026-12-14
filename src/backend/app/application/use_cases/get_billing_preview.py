"""Builds the read-only case billing preview."""

from dataclasses import dataclass
from decimal import Decimal

from app.application.ports.billing_repository import BillingRepository
from app.domain.billing_strategies import BillingStrategy, CobrancaIntegral
from app.domain.expense import Expense


@dataclass(frozen=True)
class BillingPreview:
    case_id: int
    expenses: list[Expense]
    expense_total: Decimal
    informational_hours: Decimal
    # Valor que será cobrado do cliente segundo a estratégia de cobrança escolhida.
    billing_total: Decimal


class GetBillingPreviewUseCase:
    def __init__(self, repository: BillingRepository) -> None:
        self.repository = repository

    def execute(
        self, case_id: int, strategy: BillingStrategy | None = None
    ) -> BillingPreview:
        if self.repository.get_case(case_id) is None:
            raise LookupError("Caso não encontrado.")

        strategy = strategy or CobrancaIntegral()
        expenses = self.repository.get_unbilled_expenses(case_id)
        total = sum((expense.amount for expense in expenses), Decimal("0.00"))
        billing_total = sum(
            (strategy.calcular(expense) for expense in expenses), Decimal("0.00")
        )
        hours = Decimal(str(self.repository.get_case_hours(case_id)))
        return BillingPreview(
            case_id=case_id,
            expenses=expenses,
            expense_total=total,
            informational_hours=hours,
            billing_total=billing_total,
        )
