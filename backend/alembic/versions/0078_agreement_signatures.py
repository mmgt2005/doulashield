"""Create agreement_signatures table.

Revision ID: 0078
Revises: 0077
Create Date: 2026-12-01
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0078"
down_revision = "0077"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "agreement_signatures",
        sa.Column("id", sa.UUID(), nullable=False, server_default=sa.text("gen_random_uuid()")),
        sa.Column("client_agreement_id", sa.UUID(), nullable=False),
        sa.Column("signer", sa.String(), nullable=False),
        sa.Column("typed_name", sa.String(), nullable=False),
        sa.Column("signed_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("ip_address", sa.String(), nullable=True),
        sa.Column("user_agent", sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["client_agreement_id"], ["public.client_agreements.id"], ondelete="CASCADE"),
        schema="public",
    )


def downgrade() -> None:
    op.drop_table("agreement_signatures", schema="public")
