import uuid
from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class ClientAgreement(Base):
    __tablename__ = "client_agreements"
    __table_args__ = {"schema": "public"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("public.patients.id", ondelete="CASCADE"), nullable=False)
    provider_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("public.users.id", ondelete="CASCADE"), nullable=False)
    nh_referral_id: Mapped[str | None] = mapped_column(String, ForeignKey("public.nh_referrals.nurturher_referral_id"), nullable=True)
    template_version: Mapped[int] = mapped_column(Integer, nullable=False)
    base_text_version: Mapped[str] = mapped_column(String, nullable=False, server_default="v1")
    merged_fields: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default="{}")
    payment_type: Mapped[str] = mapped_column(String, nullable=False)
    medicaid_plan_code: Mapped[str | None] = mapped_column(String, nullable=True)
    covered_services: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String, nullable=False, server_default="draft")
    rendered_html: Mapped[str | None] = mapped_column(Text, nullable=True)
    pdf_url: Mapped[str | None] = mapped_column(String, nullable=True)
    document_sha256: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
