"""SQLAlchemy implementation of expense/invoice persistence."""

from datetime import date
from decimal import Decimal

from sqlalchemy import func, update
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session, joinedload

from app.application.ports.billing_repository import BillingCase, BillingRepository
from app.domain.billing_strategies import BillingStrategy, CobrancaIntegral
from app.domain.expense import Expense, ExpenseReceipt
from app.domain.invoice import Invoice, PaymentStatus
from app.infrastructure.database.models.case_model import CaseModel
from app.infrastructure.database.models.expense_model import ExpenseModel
from app.infrastructure.database.models.field_activity_model import FieldActivityModel
from app.infrastructure.database.models.invoice_model import InvoiceModel
from app.infrastructure.database.models.task_model import TaskModel


class SqlAlchemyBillingRepository(BillingRepository):
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_cases(self) -> list[BillingCase]:
        cases = self.db.query(CaseModel).order_by(CaseModel.id.desc()).all()
        return [self._to_case(case) for case in cases]

    def get_case(self, case_id: int) -> BillingCase | None:
        case = self.db.get(CaseModel, case_id)
        return self._to_case(case) if case else None

    def list_expenses(self, case_id: int) -> list[Expense]:
        models = (
            self.db.query(ExpenseModel)
            .filter(ExpenseModel.case_id == case_id)
            .order_by(ExpenseModel.date.desc(), ExpenseModel.id.desc())
            .all()
        )
        return [self._to_expense(model) for model in models]

    def save_expense(self, expense: Expense) -> Expense:
        model = ExpenseModel(
            case_id=expense.case_id,
            invoice_id=expense.invoice_id,
            description=expense.description,
            amount=expense.amount,
            date=expense.date,
            expense_type=expense.expense_type,
            receipt_storage_key=expense.receipt.storage_key if expense.receipt else None,
            receipt_filename=expense.receipt.filename if expense.receipt else None,
            receipt_content_type=expense.receipt.content_type if expense.receipt else None,
            receipt_size_bytes=expense.receipt.size_bytes if expense.receipt else None,
            receipt_checksum=expense.receipt.checksum if expense.receipt else None,
        )
        try:
            self.db.add(model)
            self.db.commit()
            self.db.refresh(model)
        except Exception:
            self.db.rollback()
            raise
        return self._to_expense(model)

    def get_unbilled_expenses(self, case_id: int) -> list[Expense]:
        models = (
            self.db.query(ExpenseModel)
            .filter(
                ExpenseModel.case_id == case_id,
                ExpenseModel.invoice_id.is_(None),
            )
            .order_by(ExpenseModel.date, ExpenseModel.id)
            .all()
        )
        return [self._to_expense(model) for model in models]

    def get_case_hours(self, case_id: int) -> Decimal:
        hours = (
            self.db.query(func.coalesce(func.sum(FieldActivityModel.hours_spent), 0))
            .join(TaskModel, FieldActivityModel.task_id == TaskModel.id)
            .filter(TaskModel.case_id == case_id)
            .scalar()
        )
        return Decimal(str(hours)).quantize(Decimal("0.01"))

    def issue_invoice(
        self,
        case_id: int,
        issue_date: date,
        strategy: BillingStrategy | None = None,
    ) -> Invoice:
        strategy = strategy or CobrancaIntegral()
        try:
            case = self.db.get(CaseModel, case_id)
            if case is None:
                raise LookupError("Caso não encontrado.")
            pending = (
                self.db.query(ExpenseModel)
                .filter(
                    ExpenseModel.case_id == case_id,
                    ExpenseModel.invoice_id.is_(None),
                )
                .order_by(ExpenseModel.id)
                .with_for_update()
                .all()
            )
            if not pending:
                raise ValueError("O caso não possui despesas pendentes.")

            # Strategy: o valor cobrado de cada despesa depende da regra escolhida.
            total = sum(
                (strategy.calcular(self._to_expense(row)) for row in pending),
                Decimal("0.00"),
            )
            hours = self.get_case_hours(case_id)
            invoice_model = InvoiceModel(
                case_id=case_id,
                total_value=total,
                issue_date=issue_date,
                payment_status=PaymentStatus.PENDING,
                informational_hours=hours,
            )
            self.db.add(invoice_model)
            self.db.flush()

            for expense in pending:
                changed = self.db.execute(
                    update(ExpenseModel)
                    .where(
                        ExpenseModel.id == expense.id,
                        ExpenseModel.case_id == case_id,
                        ExpenseModel.invoice_id.is_(None),
                    )
                    .values(invoice_id=invoice_model.id)
                ).rowcount
                if changed != 1:
                    raise RuntimeError("Uma despesa já foi consolidada por outra emissão.")

            self.db.commit()
            self.db.refresh(invoice_model)
            expense_models = (
                self.db.query(ExpenseModel)
                .filter(ExpenseModel.invoice_id == invoice_model.id)
                .order_by(ExpenseModel.id)
                .all()
            )
            return self._to_invoice(invoice_model, expense_models)
        except OperationalError as error:
            self.db.rollback()
            raise RuntimeError(
                "A emissão concorrente da fatura entrou em conflito. Tente novamente."
            ) from error
        except Exception:
            self.db.rollback()
            raise

    def list_client_invoices(
        self, client_id: int, status_filter: PaymentStatus | None = None
    ) -> list[Invoice]:
        query = (
            self.db.query(InvoiceModel)
            .join(CaseModel, InvoiceModel.case_id == CaseModel.id)
            .filter(CaseModel.client_id == client_id)
        )
        if status_filter:
            query = query.filter(InvoiceModel.payment_status == status_filter)
        return [self._to_invoice(model) for model in query.order_by(InvoiceModel.issue_date.desc()).all()]

    def get_client_invoice(self, invoice_id: int, client_id: int) -> Invoice | None:
        model = (
            self.db.query(InvoiceModel)
            .options(joinedload(InvoiceModel.expenses))
            .join(CaseModel, InvoiceModel.case_id == CaseModel.id)
            .filter(
                InvoiceModel.id == invoice_id,
                CaseModel.client_id == client_id,
            )
            .first()
        )
        if model is None:
            return None
        return self._to_invoice(model, model.expenses)

    def get_expense(self, expense_id: int) -> Expense | None:
        model = self.db.get(ExpenseModel, expense_id)
        return self._to_expense(model) if model else None

    def delete_expense(self, expense_id: int) -> tuple[bool, str | None]:
        expense_model = self.db.get(ExpenseModel, expense_id)
        if expense_model is None:
            raise LookupError("Despesa não encontrada.")
        if expense_model.invoice_id is not None:
            raise ValueError("Não é possível excluir uma despesa que já foi faturada.")
        storage_key = expense_model.receipt_storage_key
        self.db.delete(expense_model)
        self.db.commit()
        return True, storage_key

    def update_invoice_status(
        self, invoice_id: int, status: PaymentStatus
    ) -> Invoice:
        invoice_model = (
            self.db.query(InvoiceModel)
            .options(joinedload(InvoiceModel.expenses))
            .filter(InvoiceModel.id == invoice_id)
            .first()
        )
        if invoice_model is None:
            raise LookupError("Fatura não encontrada.")
        invoice_model.payment_status = status
        if status == PaymentStatus.CANCELLED:
            self.db.execute(
                update(ExpenseModel)
                .where(ExpenseModel.invoice_id == invoice_id)
                .values(invoice_id=None)
            )
        self.db.commit()
        self.db.refresh(invoice_model)
        expense_models = (
            self.db.query(ExpenseModel)
            .filter(ExpenseModel.invoice_id == invoice_model.id)
            .order_by(ExpenseModel.id)
            .all()
        )
        return self._to_invoice(invoice_model, expense_models)

    def list_case_invoices(self, case_id: int) -> list[Invoice]:
        models = (
            self.db.query(InvoiceModel)
            .options(joinedload(InvoiceModel.expenses))
            .filter(InvoiceModel.case_id == case_id)
            .order_by(InvoiceModel.issue_date.desc(), InvoiceModel.id.desc())
            .all()
        )
        return [self._to_invoice(model, model.expenses) for model in models]

    def get_invoice(self, invoice_id: int) -> Invoice | None:
        model = (
            self.db.query(InvoiceModel)
            .options(joinedload(InvoiceModel.expenses))
            .filter(InvoiceModel.id == invoice_id)
            .first()
        )
        if model is None:
            return None
        return self._to_invoice(model, model.expenses)

    @staticmethod
    def _to_case(model: CaseModel) -> BillingCase:
        return BillingCase(
            case_id=model.id,
            title=model.title,
            status=model.status,
            client_id=model.client_id,
        )

    @staticmethod
    def _to_expense(model: ExpenseModel) -> Expense:
        receipt = None
        if model.receipt_storage_key:
            receipt = ExpenseReceipt(
                storage_key=model.receipt_storage_key,
                filename=model.receipt_filename,
                content_type=model.receipt_content_type,
                size_bytes=model.receipt_size_bytes,
                checksum=model.receipt_checksum,
            )
        return Expense(
            expense_id=model.id,
            case_id=model.case_id,
            invoice_id=model.invoice_id,
            description=model.description,
            amount=Decimal(model.amount),
            date=model.date,
            expense_type=model.expense_type,
            receipt=receipt,
        )

    @classmethod
    def _to_invoice(
        cls, model: InvoiceModel, expenses: list[ExpenseModel] | None = None
    ) -> Invoice:
        return Invoice(
            invoice_id=model.id,
            case_id=model.case_id,
            total_amount=Decimal(model.total_value),
            issue_date=model.issue_date,
            payment_status=model.payment_status,
            informational_hours=Decimal(model.informational_hours or 0),
            expenses=[cls._to_expense(expense) for expense in expenses or []],
        )
