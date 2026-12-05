import uuid
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Double, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Patient(Base):
    __tablename__ = "patients"
    __table_args__ = {"schema": "public"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    provider_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("public.users.id"), nullable=False
    )
    # Fernet ciphertext — decrypted in service layer, never logged
    name_encrypted: Mapped[str] = mapped_column(String, nullable=False)
    medicaid_id_encrypted: Mapped[str] = mapped_column(String, nullable=False)
    mco: Mapped[str | None] = mapped_column(String, nullable=True)
    date_of_birth: Mapped[date | None] = mapped_column(Date, nullable=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    latitude: Mapped[float | None] = mapped_column(Double, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Double, nullable=True)
    gender: Mapped[str] = mapped_column(String(1), server_default="F", nullable=False)
    email: Mapped[str | None] = mapped_column(Text, nullable=True)
    referring_provider_npi: Mapped[str | None] = mapped_column(String(10), nullable=True)
    referring_provider_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    has_other_insurance: Mapped[bool] = mapped_column(Boolean, server_default="false", nullable=False)
    medicaid_card_image_path: Mapped[str | None] = mapped_column(String, nullable=True)
    policy_group: Mapped[str | None] = mapped_column(String, nullable=True)
    eligibility_status: Mapped[str | None] = mapped_column(String, nullable=True)
    eligibility_checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    ma589_signed_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    ma589_status: Mapped[str | None] = mapped_column(String, nullable=True)
    ma589_file: Mapped[str | None] = mapped_column(String, nullable=True)
    ma589_practitioner_name: Mapped[str | None] = mapped_column(String, nullable=True)
    ma589_practitioner_credentials: Mapped[str | None] = mapped_column(String, nullable=True)
    ma589_signed_on: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    provider: Mapped["User"] = relationship(back_populates="patients")  # type: ignore[name-defined]
    soap_notes: Mapped[list["SOAPNote"]] = relationship(back_populates="patient", cascade="all, delete-orphan")  # type: ignore[name-defined]
    prenatal_postnatal_logs: Mapped[list["PrenatalPostnatalLog"]] = relationship(back_populates="patient", cascade="all, delete-orphan")  # type: ignore[name-defined]
    birth_logs: Mapped[list["BirthLog"]] = relationship(back_populates="patient", cascade="all, delete-orphan")  # type: ignore[name-defined]
    visits: Mapped[list["Visit"]] = relationship(back_populates="patient", cascade="all, delete-orphan")  # type: ignore[name-defined]
