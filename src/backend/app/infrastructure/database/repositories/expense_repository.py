from typing import List, Optional
from sqlalchemy.orm import Session

from app.infrastructure.database.models.expense_model import ExpenseModel
from app.infrastructure.database.models.case_model import CaseModel


class ExpenseRepository:
    """
    Repositório de persistência de despesas (UC07).
    """

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, expense_id: int) -> Optional[ExpenseModel]:
        """
        Busca uma despesa pelo ID.
        """
        return self.db.query(ExpenseModel).filter(ExpenseModel.id == expense_id).first()

    def list_by_case_id(self, case_id: int) -> List[ExpenseModel]:
        """
        Lista todas as despesas vinculadas a um caso.
        """
        return (
            self.db.query(ExpenseModel)
            .filter(ExpenseModel.case_id == case_id)
            .order_by(ExpenseModel.date.desc())
            .all()
        )

    def list_all_cases(self) -> List[CaseModel]:
        """
        Lista todos os casos disponíveis para vinculação de despesas.
        """
        return self.db.query(CaseModel).all()

    def get_case_by_id(self, case_id: int) -> Optional[CaseModel]:
        """
        Verifica se um caso existe.
        """
        return self.db.query(CaseModel).filter(CaseModel.id == case_id).first()

    def save(self, expense: ExpenseModel) -> ExpenseModel:
        """
        Salva ou atualiza uma despesa no banco de dados.
        """
        self.db.add(expense)
        self.db.commit()
        self.db.refresh(expense)
        return expense
