from datetime import date

class Expense:  # Despesa
    def __init__(self, expense_id: int, description: str, amount: float, date: date, type: str):
        self.expense_id = expense_id    # idDespesa
        self.description = description  # descricao
        self.amount = amount            # valor
        self.date = date                # data
        self.type = type                # tipo