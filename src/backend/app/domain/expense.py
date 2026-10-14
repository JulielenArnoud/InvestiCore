from datetime import date
from typing import Optional


class Expense:  # Despesa
    """
    Entidade de Domínio representando uma Despesa vinculada a um caso / fatura.
    """

    def __init__(
        self,
        expense_id: Optional[int],
        description: str,
        amount: float,
        date: date,
        expense_type: Optional[str] = None,
        type: Optional[str] = None,
        case_id: Optional[int] = None,
        receipt_url: Optional[str] = None,
    ):
        # expense_type tem prioridade; type é mantido como alias legado.
        resolved_type = expense_type or type or "OUTROS"
        self.expense_id = expense_id
        self.description = description
        self.amount = amount
        self.date = date
        self.expense_type = resolved_type
        self.type = resolved_type
        self.case_id = case_id
        self.receipt_url = receipt_url
        self.is_consolidated: bool = False

        self.validar()

    def validar(self) -> None:
        """
        Valida regras de negócio da despesa:
        - O valor deve ser estritamente positivo (> 0).
        - A descrição não pode ser vazia.
        """
        if self.amount <= 0:
            raise ValueError("O valor da despesa deve ser maior que zero.")
        if not self.description or not self.description.strip():
            raise ValueError("A descrição da despesa é obrigatória.")

    def consolidar(self) -> None:
        """
        Marks the expense as consolidated in the invoice.
        """
        self.is_consolidated = True
