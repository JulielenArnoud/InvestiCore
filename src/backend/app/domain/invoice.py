import enum
from datetime import date
from decimal import Decimal

from app.domain.expense import Expense


# Enumerador para os status do pagamento
class PaymentStatus(str, enum.Enum):
    PENDING = "PENDING"         # Pendente
    PAID = "PAID"               # Pago
    CANCELLED = "CANCELLED"     # Cancelado
    OVERDUE = "OVERDUE"         # Reembolsado


class Invoice:  # Fatura
    def __init__(
        self,
        invoice_id: int | None,
        total_amount: Decimal,
        issue_date: date,
        payment_status: PaymentStatus = PaymentStatus.PENDING,
        *,
        case_id: int | None = None,
        informational_hours: Decimal = Decimal("0.00"),
        expenses: list[Expense] | None = None,
    ):
        self.invoice_id = invoice_id            # idFatura
        self.case_id = case_id
        self.total_amount = Decimal(str(total_amount))  # valorTotal
        self.issue_date = issue_date            # dataEmissao
        self.payment_status = payment_status    # statusPagamento
        self.informational_hours = Decimal(str(informational_hours))
        self.expenses: list[Expense] = list(expenses or [])

    def associar_despesa(self, despesa: Expense) -> None:
        """
        Consolidates the expense, adds it to the list and updates the total amount.
        """
        despesa.consolidar()
        self.expenses.append(despesa)
        self.total_amount += despesa.amount
