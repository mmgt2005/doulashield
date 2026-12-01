"""Create nh_referrals table.

Revision ID: 0072
Revises: 0071
Create Date: 2026-12-01
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0072"
down_revision = "0071"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "nh_referrals",
        sa.Column("id", sa.UUID(), nullable=False, server_default=sa.text("gen_random_uuid()")),
        sa.Column("nurturher_referral_id", sa.String(), nullable=False),
        sa.Column("ds_client_id", sa.String(), nullable=False),
        sa.Column("patient_id", sa.UUID(), nullable=True),
        sa.Column("provider_id", sa.UUID(), nullable=False),
        sa.Column("first_name", sa.String(), nullable=False),
        sa.Column("last_name", sa.String(), nullable=False),
        sa.Column("phone", sa.String(), nullable=True),
        sa.Column("email", sa.String(), nullable=True),
        sa.Column("zip", sa.String(), nullable=True),
        sa.Column("stage", sa.String(), nullable=True),
        sa.Column("due_or_birth_date", sa.Date(), nullable=True),
        sa.Column("services_requested", JSONB(), nullable=False, server_default="[]"),
        sa.Column("payment_type", sa.String(), nullable=True),
        sa.Column("medicaid_plan_code", sa.String(), nullable=True),
        sa.Column("message_summary", sa.Text(), nullable=True),
        sa.Column("consent_data", JSONB(), nullable=False, server_default="{}"),
        sa.Column("status", sa.String(), nullable=False, server_default="client_created"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("nurturher_referral_id"),
        sa.UniqueConstraint("ds_client_id"),
        sa.ForeignKeyConstraint(["patient_id"], ["public.patients.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["provider_id"], ["public.users.id"], ondelete="CASCADE"),
        schema="public",
    )


def downgrade() -> None:
    op.drop_table("nh_referrals", schema="public")
