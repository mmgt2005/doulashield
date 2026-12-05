from __future__ import annotations

import hashlib
import re
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.agreement_event import AgreementEvent
from app.models.agreement_signature import AgreementSignature
from app.models.agreement_signing_token import AgreementSigningToken
from app.models.agreement_template import AgreementTemplate
from app.models.client_agreement import ClientAgreement
from app.models.nh_referral import NHReferral
from app.models.patient import Patient
from app.models.user import User
from app.schemas.agreement import (
    AgreementTemplateCreate,
    ClientAgreementRead,
    ReadinessCheck,
    ReadinessMissingField,
    SigningPageResponse,
    SigningSessionRequest,
    SigningSessionResponse,
)


_TEMPLATE_DIR = Path(__file__).parent.parent / "agreement_text"


def _load_base_text(version: str = "v1") -> str:
    path = _TEMPLATE_DIR / f"agreement_base_{version}.md"
    if path.exists():
        return path.read_text()
    return ""


def _render_html(merged: dict, base_text: str, sections: list[str]) -> str:
    text = base_text

    # Strip conditional blocks not in sections
    for block in re.findall(r"\[([^\]]+)\].*?\[/\1\]", text, re.DOTALL):
        pattern = rf"\[{re.escape(block)}\](.*?)\[/{re.escape(block)}\]"
        if block in sections:
            text = re.sub(pattern, r"\1", text, flags=re.DOTALL)
        else:
            text = re.sub(pattern, "", text, flags=re.DOTALL)

    # Replace {{field}} placeholders
    for key, val in merged.items():
        text = text.replace("{{" + key + "}}", str(val) if val is not None else "")

    # Convert basic markdown to HTML
    lines = text.split("\n")
    html_lines = []
    for line in lines:
        line = line.strip()
        if line.startswith("# "):
            html_lines.append(f"<h1>{line[2:]}</h1>")
        elif line.startswith("## "):
            html_lines.append(f"<h2>{line[3:]}</h2>")
        elif line.startswith("### "):
            html_lines.append(f"<h3>{line[4:]}</h3>")
        elif line.startswith("---"):
            html_lines.append("<hr>")
        elif line.startswith("**") and line.endswith("**"):
            html_lines.append(f"<strong>{line[2:-2]}</strong>")
        elif line == "":
            html_lines.append("<br>")
        else:
            html_lines.append(f"<p>{line}</p>")

    return "\n".join(html_lines)


async def get_latest_template(db: AsyncSession, provider_id: uuid.UUID) -> Optional[AgreementTemplate]:
    result = await db.execute(
        select(AgreementTemplate)
        .where(AgreementTemplate.provider_id == provider_id)
        .order_by(AgreementTemplate.created_at.desc())
        .limit(1)
    )
    return result.scalar_one_or_none()


async def save_template(
    db: AsyncSession,
    provider_id: uuid.UUID,
    body: AgreementTemplateCreate,
) -> AgreementTemplate:
    template = AgreementTemplate(
        provider_id=provider_id,
        **body.model_dump(exclude_none=True),
    )
    db.add(template)
    await db.commit()
    await db.refresh(template)
    return template


async def check_readiness(
    db: AsyncSession,
    provider_id: uuid.UUID,
    patient_id: uuid.UUID,
) -> ReadinessCheck:
    missing: list[ReadinessMissingField] = []

    template = await get_latest_template(db, provider_id)
    if not template:
        missing.append(
            ReadinessMissingField(
                field="agreement_template",
                label="Service Agreement Template",
                where_to_fix="Settings → Service Agreement",
            )
        )

    patient_result = await db.execute(select(Patient).where(Patient.id == patient_id))
    patient = patient_result.scalar_one_or_none()

    if patient:
        if not patient.email:
            missing.append(
                ReadinessMissingField(
                    field="client_email",
                    label="Client email address",
                    where_to_fix="Client profile",
                )
            )
    else:
        missing.append(
            ReadinessMissingField(
                field="client",
                label="Client record",
                where_to_fix="Client profile",
            )
        )

    return ReadinessCheck(ready=len(missing) == 0, missing=missing)


async def generate_agreement(
    db: AsyncSession,
    provider_id: uuid.UUID,
    patient_id: uuid.UUID,
    nh_referral_id: Optional[str] = None,
    payment_type: str = "medicaid",
    covered_services: Optional[list[str]] = None,
    merged_overrides: Optional[dict] = None,
) -> ClientAgreement:
    template = await get_latest_template(db, provider_id)
    if not template:
        raise HTTPException(status_code=400, detail="No active agreement template found")

    patient_result = await db.execute(select(Patient).where(Patient.id == patient_id))
    patient = patient_result.scalar_one_or_none()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    provider_result = await db.execute(select(User).where(User.id == provider_id))
    provider = provider_result.scalar_one_or_none()

    from app.core.encryption import decrypt_field
    client_name = decrypt_field(patient.name_encrypted) if patient.name_encrypted else ""

    merged: dict = {}
    if template:
        # Map template column names → base-text {{placeholder}} keys
        backup = ""
        if template.backup_doula_name:
            backup = template.backup_doula_name
            if template.backup_doula_phone:
                backup += f", {template.backup_doula_phone}"

        private_pay_fee = ""
        if template.private_pay_fee_cents:
            private_pay_fee = f"${template.private_pay_fee_cents // 100:,.0f}"

        deposit = ""
        if template.deposit_cents:
            deposit = f"${template.deposit_cents // 100:,.0f}"

        services_list = template.services or []
        services_str = ", ".join(
            s.replace("_", " ").title() for s in services_list
        ) if services_list else ""

        payment_methods_val = template.payment_methods or []
        if isinstance(payment_methods_val, list):
            payment_methods_str = ", ".join(str(x) for x in payment_methods_val)
        elif isinstance(payment_methods_val, dict):
            payment_methods_str = ", ".join(k for k, v in payment_methods_val.items() if v)
        else:
            payment_methods_str = ""

        doula_email = template.client_email or (provider.contact_email if provider else "") or (provider.email if provider else "")
        doula_phone = template.client_phone or (provider.provider_phone if provider else "")

        def _humanize(val: str | None) -> str:
            if val and "_" in val:
                return val.replace("_", " ")
            return val or ""

        merged = {
            "Doula legal name": template.legal_name or "",
            "Doula business name": template.business_name or template.legal_name or "",
            "Doula phone": doula_phone or "",
            "Doula email": doula_email or "",
            "Services provided": services_str,
            "Prenatal visits": str(template.prenatal_visits) if template.prenatal_visits else "",
            "Postpartum visits": str(template.postpartum_visits) if template.postpartum_visits else "",
            "Visit length": _humanize(template.visit_length),
            "Postpartum period weeks": str(template.postpartum_period_weeks) if template.postpartum_period_weeks else "",
            "Contact hours": _humanize(template.contact_hours),
            "Response time": _humanize(template.response_time),
            "On-call start week": str(template.on_call_start_week) if template.on_call_start_week else "",
            "On-call end": _humanize(template.on_call_end),
            "Backup doula name and phone": backup,
            "Private-pay fee": private_pay_fee,
            "Deposit": deposit,
            "Payment schedule": _humanize(template.payment_schedule),
            "Refund terms": _humanize(template.refund_terms),
            "Accepted payment methods": payment_methods_str,
            "Insurance carrier and policy": template.insurance_carrier_policy or "",
            "Mother legal name": client_name,
            "Agreement date": datetime.now(timezone.utc).strftime("%B %d, %Y"),
            "Start date": datetime.now(timezone.utc).strftime("%B %d, %Y"),
            "Client Medicaid plan": getattr(patient, "mco", "") or "",
            "Medicaid covered services": ", ".join(
                s.replace("_", " ").title() for s in (covered_services or [])
            ),
            "Mother's cost under Medicaid": "$0.00" if payment_type == "medicaid" else "",
            "PCB certification number": "",
            "Doula signed at": "{{Doula signed at}}",
            "Client signed at": "{{Client signed at}}",
        }

    if merged_overrides:
        merged.update(merged_overrides)

    sections = []
    if payment_type == "medicaid":
        sections.append("Medicaid")
    else:
        sections.append("Private pay")
    if template and template.labor_support_included:
        sections.append("labor_support")
    if template and bool(template.insurance_carrier_policy):
        sections.append("insurance")

    base_text = _load_base_text()
    rendered_html = _render_html(merged, base_text, sections)

    doc_hash = hashlib.sha256(rendered_html.encode()).hexdigest()

    agreement = ClientAgreement(
        patient_id=patient_id,
        provider_id=provider_id,
        nh_referral_id=nh_referral_id,
        template_version=template.version if template else None,
        payment_type=payment_type,
        covered_services=covered_services or [],
        merged_fields=merged,
        status="draft",
        rendered_html=rendered_html,
        document_sha256=doc_hash,
    )
    db.add(agreement)
    await db.flush()  # assign agreement.id before creating FK reference

    _record_event(db, agreement_id=agreement.id, actor="system", from_status=None, to_status="draft")

    await db.commit()
    await db.refresh(agreement)

    return agreement


def _record_event(
    db: AsyncSession,
    agreement_id: Optional[uuid.UUID],
    actor: str,
    from_status: Optional[str],
    to_status: str,
    ip: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> AgreementEvent:
    event = AgreementEvent(
        client_agreement_id=agreement_id,
        actor=actor,
        from_status=from_status,
        to_status=to_status,
        ip_address=ip,
        user_agent=user_agent,
    )
    db.add(event)
    return event


async def sign_as_doula(
    db: AsyncSession,
    agreement_id: uuid.UUID,
    provider_id: uuid.UUID,
    typed_name: str,
    ip: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> ClientAgreement:
    result = await db.execute(
        select(ClientAgreement).where(
            ClientAgreement.id == agreement_id,
            ClientAgreement.provider_id == provider_id,
        )
    )
    agreement = result.scalar_one_or_none()
    if not agreement:
        raise HTTPException(status_code=404, detail="Agreement not found")
    if agreement.status not in ("draft", "sent"):
        raise HTTPException(status_code=400, detail=f"Cannot sign in status {agreement.status}")

    # Check for existing doula signature
    sig_result = await db.execute(
        select(AgreementSignature).where(
            AgreementSignature.client_agreement_id == agreement_id,
            AgreementSignature.signer == "doula",
        )
    )
    if sig_result.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Doula has already signed")

    sig = AgreementSignature(
        client_agreement_id=agreement_id,
        signer="doula",
        typed_name=typed_name,
        signed_at=datetime.now(timezone.utc),
        ip_address=ip,
        user_agent=user_agent,
    )
    db.add(sig)

    old_status = agreement.status
    agreement.status = "doula_signed"
    _record_event(db, agreement_id, "doula", old_status, "doula_signed", ip, user_agent)

    await db.commit()
    await db.refresh(agreement)

    if agreement.rendered_html and "{{Doula signed at}}" in agreement.rendered_html:
        signed_at_str = sig.signed_at.strftime("%B %d, %Y at %I:%M %p UTC")
        agreement.rendered_html = agreement.rendered_html.replace("{{Doula signed at}}", signed_at_str)
        await db.commit()
        await db.refresh(agreement)

    return agreement


async def send_signing_link(
    db: AsyncSession,
    agreement_id: uuid.UUID,
    provider_id: uuid.UUID,
    return_url: Optional[str] = None,
) -> str:
    result = await db.execute(
        select(ClientAgreement).where(
            ClientAgreement.id == agreement_id,
            ClientAgreement.provider_id == provider_id,
        )
    )
    agreement = result.scalar_one_or_none()
    if not agreement:
        raise HTTPException(status_code=404, detail="Agreement not found")

    raw_token = secrets.token_urlsafe(64)
    token_obj = AgreementSigningToken(
        token=raw_token,
        client_agreement_id=agreement_id,
        token_type="link",
        expires_at=datetime.now(timezone.utc) + timedelta(days=7),
        return_url=return_url,
    )
    db.add(token_obj)

    old_status = agreement.status
    agreement.status = "sent"
    _record_event(db, agreement_id, "system", old_status, "sent")

    await db.commit()

    try:
        patient_result = await db.execute(select(Patient).where(Patient.id == agreement.patient_id))
        patient = patient_result.scalar_one_or_none()
        provider_result = await db.execute(select(User).where(User.id == agreement.provider_id))
        provider = provider_result.scalar_one_or_none()
        if patient and patient.email:
            from app.core.config import settings
            from app.core.encryption import decrypt_field
            from app.services import email_service
            client_name = decrypt_field(patient.name_encrypted) if patient.name_encrypted else "there"
            doula_name = (provider.full_name or "Your Doula") if provider else "Your Doula"
            signing_url = f"{settings.FRONTEND_ORIGIN}/sign/{raw_token}"
            await email_service.send_agreement_signing_link(
                client_email=patient.email,
                client_name=client_name,
                signing_url=signing_url,
                doula_name=doula_name,
            )
    except Exception:
        import logging as _logging
        _logging.getLogger("doulashield").exception("Failed to send signing link email")

    return raw_token


async def create_signing_session(
    db: AsyncSession,
    req: SigningSessionRequest,
) -> SigningSessionResponse:
    """Create a short-lived OTP session for NurturHer redirect flow."""
    result = await db.execute(
        select(AgreementSigningToken).where(
            AgreementSigningToken.token == req.link_token,
            AgreementSigningToken.token_type == "link",
            AgreementSigningToken.used_at.is_(None),
        )
    )
    link_token = result.scalar_one_or_none()
    if not link_token or link_token.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Invalid or expired link token")

    otp_code = str(secrets.randbelow(900000) + 100000)
    otp_hash = hashlib.sha256(otp_code.encode()).hexdigest()

    session_token_raw = secrets.token_urlsafe(32)
    session_token = AgreementSigningToken(
        token=session_token_raw,
        client_agreement_id=link_token.client_agreement_id,
        token_type="session",
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=30),
        otp_code_hash=otp_hash,
        return_url=link_token.return_url,
    )
    db.add(session_token)
    await db.commit()

    return SigningSessionResponse(session_token=session_token_raw, otp_code=otp_code)


async def verify_otp(
    db: AsyncSession,
    session_token_raw: str,
    otp_code: str,
) -> AgreementSigningToken:
    result = await db.execute(
        select(AgreementSigningToken).where(
            AgreementSigningToken.token == session_token_raw,
            AgreementSigningToken.token_type == "session",
            AgreementSigningToken.used_at.is_(None),
        )
    )
    token = result.scalar_one_or_none()
    if not token or token.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Invalid or expired session token")

    if token.otp_verified_at is not None:
        return token

    expected_hash = hashlib.sha256(otp_code.encode()).hexdigest()
    if expected_hash != token.otp_code_hash:
        raise HTTPException(status_code=400, detail="Invalid OTP code")

    token.otp_verified_at = datetime.now(timezone.utc)
    await db.commit()
    return token


async def get_signing_page(
    db: AsyncSession,
    token_raw: str,
) -> SigningPageResponse:
    result = await db.execute(
        select(AgreementSigningToken).where(
            AgreementSigningToken.token == token_raw,
            AgreementSigningToken.used_at.is_(None),
        )
    )
    token = result.scalar_one_or_none()
    if not token or token.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=404, detail="Signing link not found or expired")

    agreement_result = await db.execute(
        select(ClientAgreement).where(ClientAgreement.id == token.client_agreement_id)
    )
    agreement = agreement_result.scalar_one_or_none()
    if not agreement:
        raise HTTPException(status_code=404, detail="Agreement not found")

    provider_result = await db.execute(select(User).where(User.id == agreement.provider_id))
    provider = provider_result.scalar_one_or_none()
    doula_name = (provider.full_name or "Your Doula") if provider else "Your Doula"

    otp_required = token.token_type == "session" and token.otp_verified_at is None

    mf = agreement.merged_fields or {}
    client_cost = None
    if agreement.payment_type == "private_pay":
        fee = mf.get("private_pay_fee_cents")
        if fee is not None:
            client_cost = f"${int(fee) // 100:,}"

    agreement_summary = {
        "services": mf.get("services", []),
        "prenatal_visits": mf.get("prenatal_visits"),
        "postpartum_visits": mf.get("postpartum_visits"),
        "visit_length": mf.get("visit_length"),
        "contact_hours": mf.get("contact_hours"),
        "client_cost": client_cost,
    }

    return SigningPageResponse(
        agreement_id=agreement.id,
        token_type=token.token_type,
        agreement_summary=agreement_summary,
        rendered_html=agreement.rendered_html or "",
        doula_name=doula_name,
        otp_required=otp_required,
        agreement_status=agreement.status,
    )


async def sign_as_client(
    db: AsyncSession,
    token_raw: str,
    typed_name: str,
    ip: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> ClientAgreement:
    result = await db.execute(
        select(AgreementSigningToken).where(
            AgreementSigningToken.token == token_raw,
            AgreementSigningToken.used_at.is_(None),
        )
    )
    token = result.scalar_one_or_none()
    if not token or token.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Invalid or expired token")

    if token.token_type == "session" and token.otp_verified_at is None:
        raise HTTPException(status_code=403, detail="OTP verification required")

    agreement_result = await db.execute(
        select(ClientAgreement).where(ClientAgreement.id == token.client_agreement_id)
    )
    agreement = agreement_result.scalar_one_or_none()
    if not agreement:
        raise HTTPException(status_code=404, detail="Agreement not found")

    sig = AgreementSignature(
        client_agreement_id=agreement.id,
        signer="client",
        typed_name=typed_name,
        signed_at=datetime.now(timezone.utc),
        ip_address=ip,
        user_agent=user_agent,
    )
    db.add(sig)

    old_status = agreement.status
    agreement.status = "fully_signed"
    _record_event(db, agreement.id, "client", old_status, "fully_signed", ip, user_agent)

    token.used_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(agreement)

    if agreement.rendered_html and "{{Client signed at}}" in agreement.rendered_html:
        signed_at_str = sig.signed_at.strftime("%B %d, %Y at %I:%M %p UTC")
        agreement.rendered_html = agreement.rendered_html.replace("{{Client signed at}}", signed_at_str)
        await db.commit()
        await db.refresh(agreement)

    # Create a long-lived view token so the client can re-open the signed agreement
    view_token_raw = secrets.token_urlsafe(32)
    view_token = AgreementSigningToken(
        token=view_token_raw,
        client_agreement_id=agreement.id,
        token_type="link",
        expires_at=datetime.now(timezone.utc) + timedelta(days=365),
    )
    db.add(view_token)
    await db.commit()

    from app.core.config import settings as _settings
    view_url = f"{_settings.FRONTEND_ORIGIN}/sign/{view_token_raw}"

    # Generate PDF for email attachment
    pdf_bytes = None
    try:
        from app.services import pdf_service as _pdf_service
        pdf_bytes = _pdf_service.render_agreement_pdf(agreement)
    except Exception:
        import logging as _logging
        _logging.getLogger("doulashield").exception("PDF generation failed at signing")

    try:
        patient_result = await db.execute(select(Patient).where(Patient.id == agreement.patient_id))
        patient = patient_result.scalar_one_or_none()
        provider_result = await db.execute(select(User).where(User.id == agreement.provider_id))
        provider = provider_result.scalar_one_or_none()
        if patient and patient.email:
            from app.core.encryption import decrypt_field
            from app.services import email_service
            client_name = decrypt_field(patient.name_encrypted) if patient.name_encrypted else "there"
            doula_name = (provider.full_name or "Your Doula") if provider else "Your Doula"
            provider_email = provider.email if provider else None
            await email_service.send_agreement_signed_copy(
                client_email=patient.email,
                client_name=client_name,
                doula_name=doula_name,
                provider_email=provider_email,
                pdf_bytes=pdf_bytes,
                view_url=view_url,
            )
    except Exception:
        import logging as _logging
        _logging.getLogger("doulashield").exception("Failed to send agreement signed copy email")

    return agreement


async def void_agreement(
    db: AsyncSession,
    agreement_id: uuid.UUID,
    provider_id: uuid.UUID,
) -> ClientAgreement:
    result = await db.execute(
        select(ClientAgreement).where(
            ClientAgreement.id == agreement_id,
            ClientAgreement.provider_id == provider_id,
        )
    )
    agreement = result.scalar_one_or_none()
    if not agreement:
        raise HTTPException(status_code=404, detail="Agreement not found")
    if agreement.status == "voided":
        return agreement

    old_status = agreement.status
    agreement.status = "voided"
    _record_event(db, agreement_id, "doula", old_status, "voided")
    await db.commit()
    await db.refresh(agreement)
    return agreement


async def amend_agreement(
    db: AsyncSession,
    agreement_id: uuid.UUID,
    provider_id: uuid.UUID,
    merged_overrides: dict,
) -> ClientAgreement:
    result = await db.execute(
        select(ClientAgreement).where(
            ClientAgreement.id == agreement_id,
            ClientAgreement.provider_id == provider_id,
        )
    )
    agreement = result.scalar_one_or_none()
    if not agreement:
        raise HTTPException(status_code=404, detail="Agreement not found")

    merged = dict(agreement.merged_fields or {})
    merged.update(merged_overrides)
    agreement.merged_fields = merged

    base_text = _load_base_text()
    sections = []
    if agreement.payment_type == "medicaid":
        sections.append("Medicaid")
    else:
        sections.append("Private pay")

    rendered_html = _render_html(merged, base_text, sections)
    agreement.rendered_html = rendered_html
    agreement.document_sha256 = hashlib.sha256(rendered_html.encode()).hexdigest()

    old_status = agreement.status
    agreement.status = "amended"
    _record_event(db, agreement_id, "doula", old_status, "amended")

    await db.commit()
    await db.refresh(agreement)
    return agreement


async def end_agreement(
    db: AsyncSession,
    agreement_id: uuid.UUID,
    provider_id: uuid.UUID,
) -> ClientAgreement:
    result = await db.execute(
        select(ClientAgreement).where(
            ClientAgreement.id == agreement_id,
            ClientAgreement.provider_id == provider_id,
        )
    )
    agreement = result.scalar_one_or_none()
    if not agreement:
        raise HTTPException(status_code=404, detail="Agreement not found")

    old_status = agreement.status
    agreement.status = "ended"
    _record_event(db, agreement_id, "doula", old_status, "ended")

    await db.commit()
    await db.refresh(agreement)
    return agreement
