"""add attachment columns to contacts

Revision ID: a1c0ntact001
Revises: <PUT_YOUR_LATEST_REVISION_ID_HERE>
Create Date: 2026-09-29
"""
from alembic import op
import sqlalchemy as sa

revision = "a1c0ntact001"
down_revision = "c2584b0b6580"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # A fresh database has no contacts table yet (no earlier revision creates it)
    if not sa.inspect(op.get_bind()).has_table("contacts"):
        op.create_table(
            "contacts",
            sa.Column("id", sa.UUID(), primary_key=True),
            sa.Column("name", sa.String(255), nullable=False),
            sa.Column("email", sa.String(255), nullable=False),
            sa.Column("phone", sa.String(50), nullable=True),
            sa.Column("subject", sa.String(255), nullable=False),
            sa.Column("message", sa.Text(), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True),
                      server_default=sa.text("CURRENT_TIMESTAMP")),
        )
    existing = {c["name"] for c in sa.inspect(op.get_bind()).get_columns("contacts")}
    if "attachment_name" in existing:
        return
    op.add_column("contacts", sa.Column("attachment_name", sa.String(255), nullable=True))
    op.add_column("contacts", sa.Column("attachment_path", sa.String(500), nullable=True))


def downgrade() -> None:
    op.drop_column("contacts", "attachment_path")
    op.drop_column("contacts", "attachment_name")
