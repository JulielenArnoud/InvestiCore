from datetime import date, time
from decimal import Decimal

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.application.ports.diligence_report_repository import ReportExpenseContext
from app.domain.invoice import PaymentStatus
from app.infrastructure.database.base import Base
from app.infrastructure.database.models.case_model import CaseModel
from app.infrastructure.database.models.expense_model import ExpenseModel
from app.infrastructure.database.models.field_activity_model import FieldActivityModel
from app.infrastructure.database.models.invoice_model import InvoiceModel
from app.infrastructure.database.models.task_model import TaskModel
from app.infrastructure.database.repositories.billing_repository import (
    SqlAlchemyBillingRepository,
)
from app.infrastructure.database.repositories.diligence_report_repository import (
    DiligenceReportRepository,
)


@pytest.fixture
def billing_db():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all(
            [
                CaseModel(
                    id=1,
                    title="Caso A",
                    opening_date=date(2026, 10, 1),
                    client_id=101,
                ),
                CaseModel(
                    id=2,
                    title="Caso B",
                    opening_date=date(2026, 10, 1),
                    client_id=202,
                ),
            ]
        )
        session.add(
            InvoiceModel(
                id=10,
                case_id=2,
                issue_date=date(2026, 10, 2),
                total_value=Decimal("2.00"),
                payment_status=PaymentStatus.PENDING,
            )
        )
        session.flush()
        session.add_all(
            [
                ExpenseModel(
                    id=20,
                    case_id=2,
                    invoice_id=10,
                    description="Despesa já faturada",
                    amount=Decimal("2.00"),
                    date=date(2026, 10, 2),
                    expense_type="OUTROS",
                ),
                TaskModel(
                    id=30,
                    description="Diligência A",
                    status="in_progress",
                    deadline=date(2026, 10, 10),
                    priority="Média",
                    case_id=1,
                    assigned_investigator_id=7,
                    field_activities=[
                        FieldActivityModel(
                            investigator_id=7,
                            description="Observação de campo",
                            activity_date=date(2026, 10, 2),
                            start_time=time(9, 0),
                            end_time=time(12, 30),
                            hours_spent=3.5,
                        )
                    ],
                ),
            ]
        )
        session.commit()
        yield session
    engine.dispose()


def test_expense_is_listed_under_its_case_before_invoice(billing_db):
    repository = SqlAlchemyBillingRepository(billing_db)
    expense = ExpenseModel(
        case_id=1,
        invoice_id=None,
        description="Combustível",
        amount=Decimal("12.35"),
        date=date(2026, 10, 3),
        expense_type="TRANSPORTE",
    )
    billing_db.add(expense)
    billing_db.commit()

    result = repository.list_expenses(case_id=1)

    assert len(result) == 1
    assert result[0].case_id == 1
    assert result[0].invoice_id is None
    assert result[0].amount == Decimal("12.35")


def test_preview_sums_decimal_amounts_and_case_hours(billing_db):
    repository = SqlAlchemyBillingRepository(billing_db)
    billing_db.add_all(
        [
            ExpenseModel(
                case_id=1,
                description="Combustível",
                amount=Decimal("12.35"),
                date=date(2026, 10, 3),
                expense_type="TRANSPORTE",
            ),
            ExpenseModel(
                case_id=1,
                description="Pedágio",
                amount=Decimal("7.65"),
                date=date(2026, 10, 3),
                expense_type="TRANSPORTE",
            ),
        ]
    )
    billing_db.commit()

    pending = repository.get_unbilled_expenses(case_id=1)
    hours = repository.get_case_hours(case_id=1)

    assert sum((expense.amount for expense in pending), Decimal(0)) == Decimal("20.00")
    assert hours == Decimal("3.50")


def test_issue_invoice_links_only_unbilled_case_expenses(billing_db):
    repository = SqlAlchemyBillingRepository(billing_db)
    billing_db.add_all(
        [
            ExpenseModel(
                case_id=1,
                description="Combustível",
                amount=Decimal("12.35"),
                date=date(2026, 10, 3),
                expense_type="TRANSPORTE",
            ),
            ExpenseModel(
                case_id=1,
                description="Pedágio",
                amount=Decimal("7.65"),
                date=date(2026, 10, 3),
                expense_type="TRANSPORTE",
            ),
        ]
    )
    billing_db.commit()

    invoice = repository.issue_invoice(1, date(2026, 10, 5))
    pending_after = repository.get_unbilled_expenses(1)

    assert invoice.total_amount == Decimal("20.00")
    assert invoice.informational_hours == Decimal("3.50")
    assert len(invoice.expenses) == 2
    assert pending_after == []
    assert billing_db.query(ExpenseModel).filter_by(invoice_id=10).count() == 1


def test_issue_invoice_rolls_back_when_association_fails(billing_db):
    repository = SqlAlchemyBillingRepository(billing_db)
    billing_db.add(
        ExpenseModel(
            case_id=1,
            description="Combustível",
            amount=Decimal("12.35"),
            date=date(2026, 10, 3),
            expense_type="TRANSPORTE",
        )
    )
    billing_db.commit()

    def reject_commit(_session):
        raise RuntimeError("falha de persistência simulada")

    event.listen(billing_db, "before_commit", reject_commit)
    with pytest.raises(RuntimeError, match="falha de persistência"):
        repository.issue_invoice(1, date(2026, 10, 5))
    event.remove(billing_db, "before_commit", reject_commit)
    billing_db.rollback()

    assert billing_db.query(InvoiceModel).filter_by(case_id=1).count() == 0
    assert repository.get_unbilled_expenses(1)[0].invoice_id is None


def test_repeated_invoice_issue_cannot_associate_expense_twice(billing_db):
    repository = SqlAlchemyBillingRepository(billing_db)
    expense = ExpenseModel(
        case_id=1,
        description="Despesa única",
        amount=Decimal("9.99"),
        date=date(2026, 10, 3),
        expense_type="OUTROS",
    )
    billing_db.add(expense)
    billing_db.commit()

    first_invoice = repository.issue_invoice(1, date(2026, 10, 5))
    with pytest.raises(ValueError, match="despesas pendentes"):
        repository.issue_invoice(1, date(2026, 10, 6))

    billing_db.refresh(expense)
    assert expense.invoice_id == first_invoice.invoice_id
    assert billing_db.query(InvoiceModel).filter_by(case_id=1).count() == 1


def test_report_repository_reads_expense_case_without_invoice_join(billing_db):
    expense = ExpenseModel(
        case_id=1,
        invoice_id=None,
        description="Combustível",
        amount=Decimal("12.35"),
        date=date(2026, 10, 3),
        expense_type="TRANSPORTE",
    )
    billing_db.add(expense)
    billing_db.commit()

    contexts = DiligenceReportRepository(billing_db).get_expense_contexts([expense.id])

    assert contexts == [
        ReportExpenseContext(
            expense_id=expense.id,
            case_id=1,
            description="Combustível",
            amount=Decimal("12.35"),
            expense_date=date(2026, 10, 3),
            expense_type="TRANSPORTE",
        )
    ]
