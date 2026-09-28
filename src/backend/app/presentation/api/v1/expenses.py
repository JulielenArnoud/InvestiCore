from typing import Annotated, List
from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy.orm import Session

from app.infrastructure.database.session import get_db
from app.infrastructure.database.repositories.expense_repository import ExpenseRepository
from app.application.use_cases.expense_use_cases import (
    RegisterExpenseUseCase,
    ListCaseExpensesUseCase,
    ListCasesUseCase,
)
from app.application.dtos.expense_dto import (
    CreateExpenseDTO,
    ExpenseResponseDTO,
    CaseSummaryDTO,
)

router = APIRouter(prefix="/expenses", tags=["Expenses"])


def get_expense_repo(db: Annotated[Session, Depends(get_db)]) -> ExpenseRepository:
    return ExpenseRepository(db)


def get_register_use_case(
    repo: Annotated[ExpenseRepository, Depends(get_expense_repo)],
) -> RegisterExpenseUseCase:
    return RegisterExpenseUseCase(repo)


def get_list_expenses_use_case(
    repo: Annotated[ExpenseRepository, Depends(get_expense_repo)],
) -> ListCaseExpensesUseCase:
    return ListCaseExpensesUseCase(repo)


def get_list_cases_use_case(
    repo: Annotated[ExpenseRepository, Depends(get_expense_repo)],
) -> ListCasesUseCase:
    return ListCasesUseCase(repo)


@router.get(
    "/cases",
    response_model=List[CaseSummaryDTO],
    summary="Listar casos para registro de despesas",
    description="Retorna a lista de casos disponíveis no sistema para seleção no formulário.",
)
def list_cases(
    use_case: Annotated[ListCasesUseCase, Depends(get_list_cases_use_case)],
):
    return use_case.execute()


@router.post(
    "/",
    response_model=ExpenseResponseDTO,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar despesa no caso (UC07)",
    description="Permite ao Analista de Backoffice registrar despesas relacionadas a um caso existente.",
)
def create_expense(
    dto: CreateExpenseDTO,
    use_case: Annotated[RegisterExpenseUseCase, Depends(get_register_use_case)],
):
    try:
        return use_case.execute(dto)
    except ValueError as e:
        msg = str(e)
        if "não encontrado" in msg.lower():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=msg)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=msg)


@router.get(
    "/case/{case_id}",
    response_model=List[ExpenseResponseDTO],
    summary="Listar despesas de um caso",
    description="Retorna todas as despesas vinculadas a um determinado caso.",
)
def list_case_expenses(
    case_id: Annotated[int, Path(description="ID do caso")],
    use_case: Annotated[ListCaseExpensesUseCase, Depends(get_list_expenses_use_case)],
):
    return use_case.execute(case_id=case_id)
