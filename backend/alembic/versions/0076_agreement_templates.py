"""Create agreement_templates table.

Revision ID: 0076
Revises: 0075
Create Date: 2026-12-01
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0076"
down_revision = "0075"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "agreement_templates",
        sa.Column("id", sa.UUID(), nullable=False, server_default=sa.text("gen_random_uuid()")),
        sa.Column("provider_id", sa.UUID(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("legal_name", sa.String(), nullable=False),
        sa.Column("business_name", sa.String(), nullable=True),
        sa.Column("client_phone", sa.String(), nullable=False),
        sa.Column("client_email", sa.String(), nullable=False),
        sa.Column("services", JSONB(), nullable=False, server_default="[]"),
        sa.Column("prenatal_visits", sa.Integer(), nullable=True),
        sa.Column("postpartum_visits", sa.Integer(), nullable=True),
        sa.Column("visit_length", sa.String(), nullable=True),
        sa.Column("labor_support_included", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("postpartum_period_weeks", sa.Integer(), nullable=True),
        sa.Column("contact_hours", sa.String(), nullable=True),
        sa.Column("response_time", sa.String(), nullable=True),
        sa.Column("on_call_start_week", sa.Integer(), nullable=True),
        sa.Column("on_call_end", sa.String(), nullable=True),
        sa.Column("backup_doula_name", sa.String(), nullable=True),
        sa.Column("backup_doula_phone", sa.String(), nullable=True),
        sa.Column("accepts_private_pay", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("private_pay_fee_cents", sa.Integer(), nullable=True),
        sa.Column("deposit_cents", sa.Integer(), nullable=True),
        sa.Column("payment_schedule", sa.Text(), nullable=True),
        sa.Column("refund_terms", sa.Text(), nullable=True),
        sa.Column("payment_methods", JSONB(), nullable=True),
        sa.Column("insurance_carrier_policy", sa.String(), nullable=True),
        sa.Column("base_text_version", sa.String(), nullable=False, server_default="v1"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["provider_id"], ["public.users.id"], ondelete="CASCADE"),
        schema="public",
    )
    op.create_index("ix_agreement_templates_provider", "agreement_templates",
                    ["provider_id", "version"], schema="public")


def downgrade() -> None:
    op.drop_index("ix_agreement_templates_provider", table_name="agreement_templates", schema="public")
    op.drop_table("agreement_templates", schema="public")
