from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class ExpenseReceipt:
    storage_key: str
    filename: str
    content_type: str
    size_bytes: int
    checksum: str


class Expense:  # Despesa
    def __init__(
        self,
        expense_id: int | None,
        description: str,
        amount: Decimal,
        date: date,
        expense_type: str | None = None,
        type: str | None = None,
        case_id: int | None = None,
        invoice_id: int | None = None,
        receipt: ExpenseReceipt | None = None,
    ):
        # expense_type tem prioridade; type é mantido como alias legado.
        resolved_type = expense_type or type or "OUTROS"
        self.expense_id = expense_id
        self.description = description
        self.amount = Decimal(str(amount))
        self.date = date
        self.case_id = case_id
        self.invoice_id = invoice_id
        self.receipt = receipt
        self.expense_type = resolved_type
        self.type = resolved_type
        self.is_consolidated: bool = False

    def consolidar(self) -> None:
        """
        Marks the expense as consolidated in the invoice.
        """
        self.is_consolidated = True
