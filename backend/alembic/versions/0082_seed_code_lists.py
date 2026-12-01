"""Seed medicaid_plans and service_codes tables.

Revision ID: 0082
Revises: 0081
Create Date: 2026-12-01
"""
from __future__ import annotations

from alembic import op

revision = "0082"
down_revision = "0081"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        INSERT INTO public.medicaid_plans (code, name) VALUES
            ('amerihealth_caritas', 'AmeriHealth Caritas'),
            ('keystone_first', 'Keystone First'),
            ('upmc_for_you', 'UPMC For You'),
            ('geisinger_health_plan', 'Geisinger Health Plan'),
            ('health_partners_plans', 'Health Partners Plans'),
            ('aetna_better_health', 'Aetna Better Health'),
            ('unitedhealthcare_community', 'UnitedHealthcare Community Plan'),
            ('highmark_wholecare', 'Highmark Wholecare'),
            ('ffs', 'Fee-for-Service (FFS)')
        ON CONFLICT (code) DO NOTHING
    """)

    op.execute("""
        INSERT INTO public.service_codes (code, label, medicaid_covered) VALUES
            ('labor_support', 'Labor support (T1033)', true),
            ('prenatal_visits', 'Prenatal visits (T1032 U7)', true),
            ('postpartum_visits', 'Postpartum visits (T1032 U8)', true),
            ('crisis_bereavement', 'Crisis/bereavement visits (T1032 U9)', true),
            ('feeding_support', 'Feeding/lactation support', true),
            ('childbirth_education', 'Childbirth education', false),
            ('birth_plan_consultation', 'Birth plan consultation', false),
            ('postpartum_mental_health', 'Postpartum mental health support', true),
            ('newborn_care', 'Newborn care education', false),
            ('sibling_preparation', 'Sibling preparation', false),
            ('placenta_encapsulation', 'Placenta encapsulation', false),
            ('bereavement_support', 'Bereavement/loss support', true),
            ('home_visits', 'In-home visits', true)
        ON CONFLICT (code) DO NOTHING
    """)


def downgrade() -> None:
    op.execute("""
        DELETE FROM public.service_codes WHERE code IN (
            'labor_support','prenatal_visits','postpartum_visits','crisis_bereavement',
            'feeding_support','childbirth_education','birth_plan_consultation',
            'postpartum_mental_health','newborn_care','sibling_preparation',
            'placenta_encapsulation','bereavement_support','home_visits'
        )
    """)
    op.execute("""
        DELETE FROM public.medicaid_plans WHERE code IN (
            'amerihealth_caritas','keystone_first','upmc_for_you','geisinger_health_plan',
            'health_partners_plans','aetna_better_health','unitedhealthcare_community',
            'highmark_wholecare','ffs'
        )
    """)
