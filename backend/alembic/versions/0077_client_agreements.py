"""Create client_agreements table.

Revision ID: 0077
Revises: 0076
Create Date: 2026-12-01
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0077"
down_revision = "0076"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "client_agreements",
        sa.Column("id", sa.UUID(), nullable=False, server_default=sa.text("gen_random_uuid()")),
        sa.Column("patient_id", sa.UUID(), nullable=False),
        sa.Column("provider_id", sa.UUID(), nullable=False),
        sa.Column("nh_referral_id", sa.String(), nullable=True),
        sa.Column("template_version", sa.Integer(), nullable=False),
        sa.Column("base_text_version", sa.String(), nullable=False, server_default="v1"),
        sa.Column("merged_fields", JSONB(), nullable=False, server_default="{}"),
        sa.Column("payment_type", sa.String(), nullable=False),
        sa.Column("medicaid_plan_code", sa.String(), nullable=True),
        sa.Column("covered_services", JSONB(), nullable=True),
        sa.Column("start_date", sa.Date(), nullable=True),
        sa.Column("status", sa.String(), nullable=False, server_default="draft"),
        sa.Column("rendered_html", sa.Text(), nullable=True),
        sa.Column("pdf_url", sa.String(), nullable=True),
        sa.Column("document_sha256", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["patient_id"], ["public.patients.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["provider_id"], ["public.users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["nh_referral_id"], ["public.nh_referrals.nurturher_referral_id"]),
        schema="public",
    )
    op.create_index("ix_client_agreements_patient", "client_agreements", ["patient_id"], schema="public")
    op.create_index("ix_client_agreements_provider", "client_agreements", ["provider_id"], schema="public")


def downgrade() -> None:
    op.drop_index("ix_client_agreements_provider", table_name="client_agreements", schema="public")
    op.drop_index("ix_client_agreements_patient", table_name="client_agreements", schema="public")
    op.drop_table("client_agreements", schema="public")
