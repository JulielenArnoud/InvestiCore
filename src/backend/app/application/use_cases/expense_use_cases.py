from typing import List
from app.infrastructure.database.models.expense_model import ExpenseModel
from app.infrastructure.database.models.case_model import CaseModel
from app.infrastructure.database.repositories.expense_repository import ExpenseRepository
from app.domain.expense import Expense
from app.application.dtos.expense_dto import CreateExpenseDTO


class RegisterExpenseUseCase:
    """
    UC07 – Registrar despesas (Issue #28 / #38)
    Permite ao Analista de Backoffice registrar despesas relacionadas a um caso existente.
    """

    def __init__(self, repository: ExpenseRepository):
        self.repository = repository

    def execute(self, dto: CreateExpenseDTO) -> ExpenseModel:
        # 1. Validação de pré-condição: Caso deve existir
        case = self.repository.get_case_by_id(dto.case_id)
        if not case:
            raise ValueError(f"Caso com ID {dto.case_id} não encontrado.")

        # 2. Validação das regras de domínio
        expense_domain = Expense(
            expense_id=None,
            description=dto.description,
            amount=dto.amount,
            date=dto.expense_date,
            expense_type=dto.expense_type,
            case_id=dto.case_id,
            receipt_url=dto.receipt_url,
        )

        # 3. Mapeamento para o modelo de persistência
        expense_model = ExpenseModel(
            case_id=expense_domain.case_id,
            description=expense_domain.description,
            amount=expense_domain.amount,
            date=expense_domain.date,
            expense_type=expense_domain.expense_type,
            receipt_url=expense_domain.receipt_url,
        )

        return self.repository.save(expense_model)


class ListCaseExpensesUseCase:
    """
    Lista as despesas de um determinado caso.
    """

    def __init__(self, repository: ExpenseRepository):
        self.repository = repository

    def execute(self, case_id: int) -> List[ExpenseModel]:
        return self.repository.list_by_case_id(case_id)


class ListCasesUseCase:
    """
    Lista todos os casos existentes para seleção no formulário.
    """

    def __init__(self, repository: ExpenseRepository):
        self.repository = repository

    def execute(self) -> List[CaseModel]:
        return self.repository.list_all_cases()
