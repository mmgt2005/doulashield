"""Create agreement_signing_tokens table.

Revision ID: 0080
Revises: 0079
Create Date: 2026-12-01
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0080"
down_revision = "0079"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "agreement_signing_tokens",
        sa.Column("id", sa.UUID(), nullable=False, server_default=sa.text("gen_random_uuid()")),
        sa.Column("token", sa.String(128), nullable=False),
        sa.Column("client_agreement_id", sa.UUID(), nullable=False),
        sa.Column("token_type", sa.String(), nullable=False, server_default="link"),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("used_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("otp_code_hash", sa.String(), nullable=True),
        sa.Column("otp_verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("return_url", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("token"),
        sa.ForeignKeyConstraint(["client_agreement_id"], ["public.client_agreements.id"], ondelete="CASCADE"),
        schema="public",
    )


def downgrade() -> None:
    op.drop_table("agreement_signing_tokens", schema="public")
