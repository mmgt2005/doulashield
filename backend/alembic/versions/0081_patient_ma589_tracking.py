"""Add MA 589 tracking fields to patients table.

Revision ID: 0081
Revises: 0080
Create Date: 2026-12-01
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0081"
down_revision = "0080"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("patients", sa.Column("ma589_status", sa.String(), nullable=True), schema="public")
    op.add_column("patients", sa.Column("ma589_file", sa.String(), nullable=True), schema="public")
    op.add_column("patients", sa.Column("ma589_practitioner_name", sa.String(), nullable=True), schema="public")
    op.add_column("patients", sa.Column("ma589_practitioner_credentials", sa.String(), nullable=True), schema="public")
    op.add_column("patients", sa.Column("ma589_signed_on", sa.Date(), nullable=True), schema="public")


def downgrade() -> None:
    op.drop_column("patients", "ma589_signed_on", schema="public")
    op.drop_column("patients", "ma589_practitioner_credentials", schema="public")
    op.drop_column("patients", "ma589_practitioner_name", schema="public")
    op.drop_column("patients", "ma589_file", schema="public")
    op.drop_column("patients", "ma589_status", schema="public")
