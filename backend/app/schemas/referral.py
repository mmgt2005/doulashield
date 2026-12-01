from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel


class ReferralClientData(BaseModel):
    first_name: str
    last_name: str
    phone: Optional[str] = None
    email: Optional[str] = None
    zip: Optional[str] = None
    stage: Optional[str] = None
    due_or_birth_date: Optional[date] = None


class ReferralConsent(BaseModel):
    consented_at: datetime
    consent_version: str
    fields_shared: List[str]


class ReferralCreate(BaseModel):
    nurturher_referral_id: str
    client: ReferralClientData
    services_requested: List[str] = []
    payment_type: Optional[str] = None
    medicaid_plan_code: Optional[str] = None
    message_summary: Optional[str] = None
    consent: ReferralConsent


class ReferralRead(BaseModel):
    doulashield_client_id: str
    nurturher_referral_id: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class MedicaidCardUploadRequest(BaseModel):
    document_type: str = "medicaid_card"


class MedicaidCardUploadResponse(BaseModel):
    upload_url: str
    fields_url: str
    expires_at: datetime


class MedicaidFieldsSubmit(BaseModel):
    plan_code: str
    member_id: str
    date_of_birth: date
    token: str
