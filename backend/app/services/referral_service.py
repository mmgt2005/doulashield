from __future__ import annotations

import secrets
import uuid
from datetime import datetime, timedelta, timezone

import httpx
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.config import settings
from app.core.encryption import encrypt_field
from app.models.client_agreement import ClientAgreement
from app.models.nh_referral import NHReferral
from app.models.patient import Patient
from app.schemas.agreement import AgreementSummaryResponse
from app.schemas.referral import MedicaidCardUploadResponse, ReferralCreate, ReferralRead


async def create_referral(
    db: AsyncSession,
    provider_id: uuid.UUID,
    body: ReferralCreate,
    idempotency_key: str,
) -> NHReferral:
    result = await db.execute(
        select(NHReferral).where(NHReferral.nurturher_referral_id == idempotency_key)
    )
    existing = result.scalar_one_or_none()
    if existing:
        return existing

    ds_client_id = "DS-C-" + secrets.token_hex(4).upper()

    full_name = f"{body.client.first_name} {body.client.last_name}".strip()
    patient = Patient(
        provider_id=provider_id,
        name_encrypted=encrypt_field(full_name),
        medicaid_id_encrypted=encrypt_field(""),
        email=body.client.email,
        date_of_birth=None,
        mco=body.medicaid_plan_code,
        is_active=True,
        is_demo=False,
    )
    db.add(patient)
    await db.flush()

    referral = NHReferral(
        nurturher_referral_id=body.nurturher_referral_id,
        ds_client_id=ds_client_id,
        patient_id=patient.id,
        provider_id=provider_id,
        first_name=body.client.first_name,
        last_name=body.client.last_name,
        phone=body.client.phone,
        email=body.client.email,
        zip=body.client.zip,
        stage=body.client.stage,
        due_or_birth_date=body.client.due_or_birth_date,
        services_requested=body.services_requested,
        payment_type=body.payment_type,
        medicaid_plan_code=body.medicaid_plan_code,
        message_summary=body.message_summary,
        consent_data=body.consent.model_dump(mode="json"),
        status="client_created",
    )
    db.add(referral)
    await db.commit()
    await db.refresh(referral)
    return referral


async def get_referral(
    db: AsyncSession,
    nurturher_referral_id: str,
    provider_id: uuid.UUID,
) -> NHReferral:
    result = await db.execute(
        select(NHReferral).where(
            NHReferral.nurturher_referral_id == nurturher_referral_id,
            NHReferral.provider_id == provider_id,
        )
    )
    referral = result.scalar_one_or_none()
    if not referral:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Referral not found")
    return referral


async def get_medicaid_card_upload_url(
    db: AsyncSession,
    nurturher_referral_id: str,
    provider_id: uuid.UUID,
    document_type: str = "medicaid_card",
) -> MedicaidCardUploadResponse:
    referral = await get_referral(db, nurturher_referral_id, provider_id)

    patient_id = str(referral.patient_id) if referral.patient_id else "staging"
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")

    if document_type == "ma589":
        path = f"ma589/{patient_id}/ma589-{timestamp}.jpg"
    else:
        path = f"clients/{patient_id}/medicaid-card-{timestamp}.jpg"

    sign_url = (
        f"{settings.SUPABASE_URL}/storage/v1/object/sign/"
        f"{settings.SUPABASE_STORAGE_BUCKET}/{path}"
    )

    expires_at = datetime.now(timezone.utc) + timedelta(minutes=15)

    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.post(
            sign_url,
            json={"expiresIn": 900},
            headers={"Authorization": f"Bearer {settings.SUPABASE_SERVICE_ROLE_KEY}"},
        )
        resp.raise_for_status()
        data = resp.json()
        signed_path = data["signedURL"]
        upload_url = f"{settings.SUPABASE_URL}/storage/v1{signed_path}"

    one_time_token = secrets.token_urlsafe(32)
    fields_url = f"{settings.BACKEND_URL}/api/v1/referrals/{nurturher_referral_id}/medicaid-card?token={one_time_token}"

    return MedicaidCardUploadResponse(
        upload_url=upload_url,
        fields_url=fields_url,
        expires_at=expires_at,
    )


async def get_agreement_summary(
    db: AsyncSession,
    nurturher_referral_id: str,
    provider_id: uuid.UUID,
) -> AgreementSummaryResponse:
    referral = await get_referral(db, nurturher_referral_id, provider_id)

    if not referral.patient_id:
        return AgreementSummaryResponse(status="no_agreement")

    result = await db.execute(
        select(ClientAgreement)
        .where(ClientAgreement.nh_referral_id == nurturher_referral_id)
        .order_by(ClientAgreement.created_at.desc())
        .limit(1)
    )
    agreement = result.scalar_one_or_none()

    if not agreement:
        return AgreementSummaryResponse(status="no_agreement")

    doula_sig_result = await db.execute(
        select(ClientAgreement).where(
            ClientAgreement.id == agreement.id,
        )
    )

    from app.models.agreement_signature import AgreementSignature
    sig_result = await db.execute(
        select(AgreementSignature).where(
            AgreementSignature.client_agreement_id == agreement.id,
            AgreementSignature.signer == "doula",
        )
    )
    doula_sig = sig_result.scalar_one_or_none()

    summary = {
        "services": agreement.covered_services or [],
        "postpartum_visits": agreement.merged_fields.get("Postpartum visits"),
        "visit_length": agreement.merged_fields.get("Visit length"),
        "contact_hours": agreement.merged_fields.get("Contact hours"),
        "client_cost": "$0, billed to Medicaid" if agreement.payment_type == "medicaid" else agreement.merged_fields.get("Private-pay fee"),
    }

    return AgreementSummaryResponse(
        status=agreement.status,
        summary=summary,
        doula_signed_at=doula_sig.signed_at if doula_sig else None,
    )
