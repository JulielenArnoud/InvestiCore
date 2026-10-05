from datetime import date

from alembic.config import Config
from sqlalchemy import (
    Column,
    Date,
    Float,
    ForeignKey,
    Integer,
    MetaData,
    String,
    Table,
    create_engine,
    inspect,
    text,
)

from alembic import command


def _create_previous_billing_schema(database_url):
    engine = create_engine(database_url)
    metadata = MetaData()
    cases = Table(
        "cases",
        metadata,
        Column("id", Integer, primary_key=True),
        Column("title", String(150), nullable=False),
        Column("client_id", Integer, nullable=False),
    )
    invoices = Table(
        "invoices",
        metadata,
        Column("id", Integer, primary_key=True),
        Column("total_value", Float, nullable=False),
        Column("issue_date", Date, nullable=False),
        Column("payment_status", String(32), nullable=False),
        Column("case_id", ForeignKey("cases.id"), nullable=False),
    )
    expenses = Table(
        "expenses",
        metadata,
        Column("id", Integer, primary_key=True),
        Column("description", String(255), nullable=False),
        Column("amount", Float, nullable=False),
        Column("date", Date, nullable=False),
        Column("expense_type", String(50), nullable=False),
        Column("invoice_id", ForeignKey("invoices.id"), nullable=False),
    )
    metadata.create_all(engine)
    with engine.begin() as connection:
        connection.execute(
            cases.insert(),
            [{"id": 7, "title": "Caso existente", "client_id": 11}],
        )
        connection.execute(
            invoices.insert(),
            [
                {
                    "id": 9,
                    "total_value": 19.99,
                    "issue_date": date(2026, 9, 1),
                    "payment_status": "PENDING",
                    "case_id": 7,
                }
            ],
        )
        connection.execute(
            expenses.insert(),
            [
                {
                    "id": 13,
                    "description": "Despesa legada",
                    "amount": 19.99,
                    "date": date(2026, 8, 31),
                    "expense_type": "OUTROS",
                    "invoice_id": 9,
                }
            ],
        )
    engine.dispose()


def _upgrade(database_url):
    config = Config("alembic.ini")
    config.set_main_option("sqlalchemy.url", database_url.replace("%", "%%"))
    command.upgrade(config, "head")


def test_migration_backfills_case_preserves_invoice_and_money(tmp_path):
    database_path = tmp_path / "legacy.db"
    database_url = f"sqlite:///{database_path.as_posix()}"
    _create_previous_billing_schema(database_url)

    _upgrade(database_url)

    engine = create_engine(database_url)
    inspector = inspect(engine)
    columns = {column["name"]: column for column in inspector.get_columns("expenses")}
    with engine.connect() as connection:
        expense = connection.execute(
            text("SELECT case_id, invoice_id, amount FROM expenses WHERE id = 13")
        ).one()
        invoice = connection.execute(
            text("SELECT total_value, informational_hours FROM invoices WHERE id = 9")
        ).one()

    assert columns["case_id"]["nullable"] is False
    assert columns["invoice_id"]["nullable"] is True
    assert expense.case_id == 7
    assert expense.invoice_id == 9
    assert round(float(expense.amount), 2) == 19.99
    assert round(float(invoice.total_value), 2) == 19.99
    assert float(invoice.informational_hours) == 0.0
    engine.dispose()


def test_migrated_schema_accepts_unbilled_expense(tmp_path):
    database_path = tmp_path / "unbilled.db"
    database_url = f"sqlite:///{database_path.as_posix()}"
    _create_previous_billing_schema(database_url)

    _upgrade(database_url)

    engine = create_engine(database_url)
    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO expenses "
                "(id, case_id, description, amount, date, expense_type, invoice_id) "
                "VALUES (14, 7, 'Despesa pendente', 5.25, '2026-09-02', 'OUTROS', NULL)"
            )
        )
        unbilled = connection.execute(
            text("SELECT case_id, invoice_id, amount FROM expenses WHERE id = 14")
        ).one()

    assert unbilled.case_id == 7
    assert unbilled.invoice_id is None
    assert round(float(unbilled.amount), 2) == 5.25
    engine.dispose()
