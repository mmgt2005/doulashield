import uuid
from datetime import date, datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class AgreementTemplateCreate(BaseModel):
    legal_name: str
    business_name: Optional[str] = None
    client_phone: str
    client_email: str
    services: List[str] = []
    prenatal_visits: Optional[int] = None
    postpartum_visits: Optional[int] = None
    visit_length: Optional[str] = None
    labor_support_included: bool = False
    postpartum_period_weeks: Optional[int] = None
    contact_hours: Optional[str] = None
    response_time: Optional[str] = None
    on_call_start_week: Optional[int] = None
    on_call_end: Optional[str] = None
    backup_doula_name: Optional[str] = None
    backup_doula_phone: Optional[str] = None
    accepts_private_pay: bool = False
    private_pay_fee_cents: Optional[int] = None
    deposit_cents: Optional[int] = None
    payment_schedule: Optional[str] = None
    refund_terms: Optional[str] = None
    payment_methods: Optional[List[str]] = None
    insurance_carrier_policy: Optional[str] = None


class AgreementTemplateRead(AgreementTemplateCreate):
    id: uuid.UUID
    provider_id: uuid.UUID
    version: int
    base_text_version: str
    created_at: datetime

    class Config:
        from_attributes = True


class ReadinessMissingField(BaseModel):
    field: str
    label: str
    where_to_fix: str


class ReadinessCheck(BaseModel):
    ready: bool
    missing: List[ReadinessMissingField] = []


class ClientAgreementRead(BaseModel):
    id: uuid.UUID
    patient_id: uuid.UUID
    provider_id: uuid.UUID
    nh_referral_id: Optional[str] = None
    template_version: int
    base_text_version: str
    payment_type: str
    medicaid_plan_code: Optional[str] = None
    start_date: Optional[date] = None
    status: str
    pdf_url: Optional[str] = None
    document_sha256: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ClientAgreementWithHTML(ClientAgreementRead):
    rendered_html: Optional[str] = None
    merged_fields: Dict[str, Any] = {}


class AgreementSummaryResponse(BaseModel):
    status: str
    summary: Optional[Dict[str, Any]] = None
    doula_signed_at: Optional[datetime] = None


class SigningSessionRequest(BaseModel):
    return_url: str


class SigningSessionResponse(BaseModel):
    signing_url: str
    expires_at: datetime


class SignatureSubmit(BaseModel):
    typed_name: str
    agreed: bool


class OtpVerifyRequest(BaseModel):
    code: str


class SigningPageResponse(BaseModel):
    agreement_id: uuid.UUID
    token_type: str
    agreement_summary: Dict[str, Any]
    rendered_html: str
    doula_name: str
    otp_required: bool
    agreement_status: str


class SignAsDoulaRequest(BaseModel):
    typed_name: str


class SendSigningLinkRequest(BaseModel):
    channel: str = "email"
    return_url: str | None = None
