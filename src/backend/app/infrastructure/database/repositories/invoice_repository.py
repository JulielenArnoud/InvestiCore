from typing import List, Optional
from sqlalchemy.orm import Session, joinedload

from app.infrastructure.database.models.invoice_model import InvoiceModel
from app.infrastructure.database.models.case_model import CaseModel
from app.infrastructure.database.models.expense_model import ExpenseModel
from app.infrastructure.database.models.field_activity_model import FieldActivityModel
from app.infrastructure.database.models.task_model import TaskModel


class InvoiceRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_client_id(
        self, client_id: int, status: Optional[str] = None
    ) -> List[InvoiceModel]:
        """
        UC14: Recupera todas as faturas associadas aos casos de um determinado cliente.
        Permite filtro opcional por status do pagamento.
        """
        query = (
            self.db.query(InvoiceModel)
            .join(CaseModel, InvoiceModel.case_id == CaseModel.id)
            .filter(CaseModel.client_id == client_id)
        )
        if status:
            query = query.filter(InvoiceModel.payment_status == status)

        return query.all()

    def get_by_id_and_client(
        self, invoice_id: int, client_id: int
    ) -> Optional[InvoiceModel]:
        """
        UC14: Recupera os detalhes de uma fatura específica de um cliente,
        carregando todas as despesas associadas. Garante que outro cliente não tenha acesso.
        """
        return (
            self.db.query(InvoiceModel)
            .options(joinedload(InvoiceModel.expenses))
            .join(CaseModel, InvoiceModel.case_id == CaseModel.id)
            .filter(InvoiceModel.id == invoice_id, CaseModel.client_id == client_id)
            .first()
        )

    def get_by_id(self, invoice_id: int) -> Optional[InvoiceModel]:
        """
        Recupera fatura com despesas associadas por ID.
        """
        return (
            self.db.query(InvoiceModel)
            .options(joinedload(InvoiceModel.expenses))
            .filter(InvoiceModel.id == invoice_id)
            .first()
        )

    def list_all(self) -> List[InvoiceModel]:
        """
        Lista todas as faturas geradas (visão administrativa / Back-Office Analyst).
        """
        return self.db.query(InvoiceModel).order_by(InvoiceModel.issue_date.desc()).all()

    def get_unbilled_case_data(self, case_id: int):
        """
        UC04: Coleta dados financeiros do caso para geração de fatura:
        - Despesas vinculadas ao caso que ainda não estão em nenhuma fatura (invoice_id is None).
        - Total de horas de atividades de campo registradas nas tarefas do caso.
        """
        case = self.db.query(CaseModel).filter(CaseModel.id == case_id).first()
        if not case:
            return None, [], 0.0

        # Despesas não faturadas
        unbilled_expenses = (
            self.db.query(ExpenseModel)
            .filter(ExpenseModel.case_id == case_id, ExpenseModel.invoice_id.is_(None))
            .all()
        )

        # Horas de campo registradas nas tarefas deste caso
        activities = (
            self.db.query(FieldActivityModel)
            .join(TaskModel, FieldActivityModel.task_id == TaskModel.id)
            .filter(TaskModel.case_id == case_id)
            .all()
        )
        total_hours = sum(act.hours_spent for act in activities)

        return case, unbilled_expenses, total_hours

    def save_invoice(self, invoice: InvoiceModel, expenses_to_link: List[ExpenseModel] = None) -> InvoiceModel:
        """
        Persiste uma nova fatura e vincula as despesas consolidadas a ela.
        """
        self.db.add(invoice)
        self.db.flush()  # Garante id gerado

        if expenses_to_link:
            for exp in expenses_to_link:
                exp.invoice_id = invoice.id
                self.db.add(exp)

        self.db.commit()
        self.db.refresh(invoice)
        return invoice
