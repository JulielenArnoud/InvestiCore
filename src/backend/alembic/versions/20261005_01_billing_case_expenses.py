"""Add case-scoped unbilled expenses and receipt metadata.

Revision ID: 20261005_01
"""

from alembic import op
import sqlalchemy as sa

revision = "20261005_01"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    tables = set(inspector.get_table_names())
    # Fresh installations are created from current SQLAlchemy metadata at startup.
    if "expenses" not in tables or "invoices" not in tables:
        return

    expense_columns = {column["name"] for column in inspector.get_columns("expenses")}
    invoice_columns = {column["name"] for column in inspector.get_columns("invoices")}

    if "case_id" not in expense_columns:
        op.add_column("expenses", sa.Column("case_id", sa.Integer(), nullable=True))
        op.execute(
            sa.text(
                "UPDATE expenses SET case_id = (SELECT invoices.case_id FROM invoices "
                "WHERE invoices.id = expenses.invoice_id)"
            )
        )

    for name, type_ in (
        ("receipt_storage_key", sa.String(64)),
        ("receipt_filename", sa.String(255)),
        ("receipt_content_type", sa.String(100)),
        ("receipt_size_bytes", sa.Integer()),
        ("receipt_checksum", sa.String(80)),
    ):
        if name not in expense_columns:
            op.add_column("expenses", sa.Column(name, type_, nullable=True))

    if "invoice_id" in expense_columns:
        with op.batch_alter_table("expenses") as batch:
            batch.alter_column("invoice_id", existing_type=sa.Integer(), nullable=True)
            if "case_id" not in expense_columns:
                batch.alter_column("case_id", existing_type=sa.Integer(), nullable=False)
                if "cases" in tables:
                    batch.create_foreign_key(
                        "fk_expenses_case_id_cases", "cases", ["case_id"], ["id"]
                    )
            batch.alter_column(
                "amount",
                existing_type=sa.Float(),
                type_=sa.Numeric(12, 2),
                nullable=False,
            )
            if not any(
                "receipt_storage_key" in constraint.get("column_names", [])
                for constraint in inspector.get_unique_constraints("expenses")
            ):
                batch.create_unique_constraint(
                    "uq_expenses_receipt_storage_key", ["receipt_storage_key"]
                )
            if not any(
                "case_id" in index.get("column_names", [])
                for index in inspector.get_indexes("expenses")
            ):
                batch.create_index("ix_expenses_case_id", ["case_id"], unique=False)

    if "informational_hours" not in invoice_columns:
        op.add_column(
            "invoices",
            sa.Column(
                "informational_hours",
                sa.Numeric(8, 2),
                nullable=False,
                server_default="0",
            ),
        )
    if "total_value" in invoice_columns:
        with op.batch_alter_table("invoices") as batch:
            batch.alter_column(
                "total_value",
                existing_type=sa.Float(),
                type_=sa.Numeric(12, 2),
                nullable=False,
            )


def downgrade():
    # Deliberately irreversible: dropping case associations or receipt metadata
    # could destroy billing records. Restore from a backup instead.
    pass
