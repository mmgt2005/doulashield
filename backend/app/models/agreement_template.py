import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class AgreementTemplate(Base):
    __tablename__ = "agreement_templates"
    __table_args__ = {"schema": "public"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    provider_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("public.users.id", ondelete="CASCADE"), nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False, server_default="1")
    legal_name: Mapped[str] = mapped_column(String, nullable=False)
    business_name: Mapped[str | None] = mapped_column(String, nullable=True)
    client_phone: Mapped[str] = mapped_column(String, nullable=False)
    client_email: Mapped[str] = mapped_column(String, nullable=False)
    services: Mapped[list] = mapped_column(JSONB, nullable=False, server_default="[]")
    prenatal_visits: Mapped[int | None] = mapped_column(Integer, nullable=True)
    postpartum_visits: Mapped[int | None] = mapped_column(Integer, nullable=True)
    visit_length: Mapped[str | None] = mapped_column(String, nullable=True)
    labor_support_included: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="false")
    postpartum_period_weeks: Mapped[int | None] = mapped_column(Integer, nullable=True)
    contact_hours: Mapped[str | None] = mapped_column(String, nullable=True)
    response_time: Mapped[str | None] = mapped_column(String, nullable=True)
    on_call_start_week: Mapped[int | None] = mapped_column(Integer, nullable=True)
    on_call_end: Mapped[str | None] = mapped_column(String, nullable=True)
    backup_doula_name: Mapped[str | None] = mapped_column(String, nullable=True)
    backup_doula_phone: Mapped[str | None] = mapped_column(String, nullable=True)
    accepts_private_pay: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="false")
    private_pay_fee_cents: Mapped[int | None] = mapped_column(Integer, nullable=True)
    deposit_cents: Mapped[int | None] = mapped_column(Integer, nullable=True)
    payment_schedule: Mapped[str | None] = mapped_column(Text, nullable=True)
    refund_terms: Mapped[str | None] = mapped_column(Text, nullable=True)
    payment_methods: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    insurance_carrier_policy: Mapped[str | None] = mapped_column(String, nullable=True)
    base_text_version: Mapped[str] = mapped_column(String, nullable=False, server_default="v1")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
