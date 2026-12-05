"""Add due_date column to patients table.

Revision ID: 0083
Revises: 0082
Create Date: 2026-12-05
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0083"
down_revision = "0082"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("patients", sa.Column("due_date", sa.Date(), nullable=True), schema="public")


def downgrade() -> None:
    op.drop_column("patients", "due_date", schema="public")
