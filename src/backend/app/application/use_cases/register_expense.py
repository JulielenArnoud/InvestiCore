"""Use case for registering a case expense before invoice issuance."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from app.application.ports.billing_repository import BillingRepository
from app.domain.expense import Expense, ExpenseReceipt


@dataclass(frozen=True)
class BillingExpenseInput:
    case_id: int
    description: str
    amount: Decimal
    expense_date: date
    expense_type: str
    receipt: ExpenseReceipt | None = None


class RegisterExpenseUseCase:
    def __init__(self, repository: BillingRepository) -> None:
        self.repository = repository

    def execute(self, data: BillingExpenseInput) -> Expense:
        if self.repository.get_case(data.case_id) is None:
            raise LookupError("Caso não encontrado.")

        description = data.description.strip()
        if not description:
            raise ValueError("A descrição da despesa é obrigatória.")

        try:
            amount = Decimal(str(data.amount))
        except (ArithmeticError, ValueError):
            raise ValueError("O valor da despesa é inválido.") from None
        if not amount.is_finite() or amount <= 0:
            raise ValueError("O valor da despesa deve ser maior que zero.")
        if amount != amount.quantize(Decimal("0.01")):
            raise ValueError("O valor deve ter no máximo duas casas decimais.")
        if amount >= Decimal(10000000000):
            raise ValueError("O valor excede o limite permitido.")

        expense_type = data.expense_type.strip()
        if not expense_type:
            raise ValueError("O tipo da despesa é obrigatório.")

        return self.repository.save_expense(
            Expense(
                expense_id=None,
                description=description,
                amount=amount,
                date=data.expense_date,
                expense_type=expense_type,
                case_id=data.case_id,
                receipt=data.receipt,
            )
        )
