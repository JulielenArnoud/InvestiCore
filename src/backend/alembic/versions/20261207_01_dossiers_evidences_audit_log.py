"""Persist dossiers, evidences and the evidence audit log (issue #58).

Revision ID: 20261207_01
"""

from alembic import op
import sqlalchemy as sa

revision = "20261207_01"
down_revision = "20261005_01"
branch_labels = None
depends_on = None


def upgrade():
    tables = set(sa.inspect(op.get_bind()).get_table_names())

    if "dossiers" not in tables:
        op.create_table(
            "dossiers",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("investigation_request_id", sa.String(36), nullable=False, index=True),
            sa.Column("registration_number", sa.String(20), nullable=False, unique=True),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.Column("observations", sa.Text(), nullable=False, server_default=""),
            sa.Column("linked_entity_ids", sa.Text(), nullable=False, server_default=""),
            sa.Column("case_id", sa.Integer(), sa.ForeignKey("cases.id"), nullable=True, index=True),
        )

    if "evidences" not in tables:
        op.create_table(
            "evidences",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("dossier_id", sa.String(36), nullable=False, index=True),
            sa.Column("filename", sa.String(255), nullable=False),
            sa.Column("content_type", sa.String(150), nullable=False),
            sa.Column("content", sa.LargeBinary(), nullable=False),
            sa.Column("checksum", sa.String(64), nullable=False),
            sa.Column("uploaded_by", sa.String(255), nullable=False),
            sa.Column("uploaded_at", sa.DateTime(), nullable=False),
            sa.Column("custody_log", sa.Text(), nullable=False, server_default="[]"),
        )

    if "evidence_audit_log" not in tables:
        op.create_table(
            "evidence_audit_log",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("evidence_id", sa.String(36), nullable=False, index=True),
            sa.Column("accessed_by", sa.String(255), nullable=False),
            sa.Column("action", sa.String(50), nullable=False),
            sa.Column("accessed_at", sa.DateTime(), nullable=False, index=True),
        )


def downgrade():
    op.drop_table("evidence_audit_log")
    op.drop_table("evidences")
    op.drop_table("dossiers")
