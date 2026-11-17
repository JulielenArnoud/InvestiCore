"""Use case for registering a case expense before invoice issuance."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from app.application.ports.billing_repository import BillingRepository
from app.domain.expense import Expense, ExpenseReceipt
from app.domain.expense_events import ExpenseCreatedEvent, ExpenseEventPublisher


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
    - Notifica observadores (Padrão Observer) se um publisher for fornecido.
    """

    def __init__(
        self,
        repository: BillingRepository,
        publisher: ExpenseEventPublisher | None = None,
    ) -> None:
        self.repository = repository
        self.publisher = publisher

    def execute(self, data: BillingExpenseInput) -> Expense:
        # 1. Regra de negócio do caso de uso: o caso pai precisa existir
        if self.repository.get_case(data.case_id) is None:
            raise LookupError("Caso não encontrado.")

        # 2. PADRÃO FACTORY METHOD:
        # Cria a entidade garantindo que todas as invariantes e regras de validação
        # foram cumpridas.
        expense = Expense.create(
            case_id=data.case_id,
            description=data.description,
            amount=data.amount,
            expense_date=data.expense_date,
            expense_type=data.expense_type,
            receipt=data.receipt,
        )

        # 3. Persistência
        saved_expense = self.repository.save_expense(expense)

        # 4. PADRÃO OBSERVER (Notificação do Evento):
        # O caso de uso não sabe quem está ouvindo (auditoria, envio de email, push).
        # Ele apenas emite o evento informando que a despesa foi criada.
        if self.publisher is not None:
            self.publisher.notify(
                ExpenseCreatedEvent(
                    expense_id=saved_expense.expense_id,
                    case_id=saved_expense.case_id,
                    amount=saved_expense.amount,
                    description=saved_expense.description,
                    expense_type=saved_expense.expense_type,
                )
            )

        return saved_expense
