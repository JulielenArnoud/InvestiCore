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
    """
    Caso de Uso: Registrar Despesa (UC07).
    
    Responsabilidade: Apenas orquestrar o fluxo do caso de uso!
    - Verifica se o Caso existe.
    - Delega a criação e validação da Despesa para a Factory (Expense.create).
    - Salva a despesa persistindo no repositório.
    """

    def __init__(self, repository: BillingRepository) -> None:
        self.repository = repository

    def execute(self, data: BillingExpenseInput) -> Expense:
        # 1. Regra de negócio do caso de uso: o caso pai precisa existir
        if self.repository.get_case(data.case_id) is None:
            raise LookupError("Caso não encontrado.")

        # 2. EXPERIMENTO PADRÕES DE PROJETO:
        # Em vez de ter dezenas de 'if' validando centavos, strings e teto financeiro
        # aqui no caso de uso, delegamos essa responsabilidade para a Factory Method:
        expense = Expense.create(
            case_id=data.case_id,
            description=data.description,
            amount=data.amount,
            expense_date=data.expense_date,
            expense_type=data.expense_type,
            receipt=data.receipt,
        )

        # 3. Persistência
        return self.repository.save_expense(expense)
