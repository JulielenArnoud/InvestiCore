import enum
from datetime import date
from typing import List, Optional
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
        invoice_id: Optional[int],
        total_amount: float,
        issue_date: date,
        payment_status: PaymentStatus = PaymentStatus.PENDING,
    ):
        self.invoice_id = invoice_id            # idFatura
        self.total_amount = total_amount        # valorTotal
        self.issue_date = issue_date            # dataEmissao
        self.payment_status = payment_status    # statusPagamento
        self.expenses: List[Expense] = []       # Inicializa a lista de despesas!

    def associar_despesa(self, despesa: Expense) -> None:
        """
        Consolida a despesa, adiciona à lista e atualiza o valor total.
        """
        despesa.consolidar()
        self.expenses.append(despesa)
        self.total_amount += despesa.amount
