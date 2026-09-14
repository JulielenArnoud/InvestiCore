from datetime import date
from typing import Optional


class Expense:  # Despesa
    def __init__(
        self,
        expense_id: Optional[int],
        description: str,
        amount: float,
        date: date,
        expense_type: Optional[str] = None,
        type: Optional[str] = None,
    ):
        resolved_type = expense_type or type or "OUTROS"
        self.expense_id = expense_id
        self.description = description
        self.amount = amount
        self.date = date
        self.expense_type = resolved_type
        self.type = resolved_type
        self.is_consolidated: bool = False

    def consolidar(self) -> None:
        """
        Marca a despesa como consolidada na fatura.
        """
        self.is_consolidated = True
