from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.dependencies import CurrentUser, get_current_user, get_db
from app.models.client_agreement import ClientAgreement
from app.schemas.agreement import (
    AgreementTemplateCreate,
    AgreementTemplateRead,
    ClientAgreementRead,
    ClientAgreementWithHTML,
    ReadinessCheck,
    SendSigningLinkRequest,
    SignAsDoulaRequest,
)
from app.services import agreement_service, pdf_service

router = APIRouter(prefix="/agreements", tags=["agreements"])


@router.get("/template", response_model=AgreementTemplateRead | None)
async def get_template(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> AgreementTemplateRead | None:
    tmpl = await agreement_service.get_latest_template(db, current_user.id)
    if not tmpl:
        return None
    return AgreementTemplateRead.model_validate(tmpl)


@router.post("/template", response_model=AgreementTemplateRead, status_code=status.HTTP_201_CREATED)
async def save_template(
    body: AgreementTemplateCreate,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> AgreementTemplateRead:
    tmpl = await agreement_service.save_template(db, current_user.id, body)
    return AgreementTemplateRead.model_validate(tmpl)


@router.get("/readiness/{patient_id}", response_model=ReadinessCheck)
async def check_readiness(
    patient_id: UUID,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> ReadinessCheck:
    return await agreement_service.check_readiness(db, current_user.id, patient_id)


@router.post("", response_model=ClientAgreementRead, status_code=status.HTTP_201_CREATED)
async def generate_agreement(
    body: dict,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> ClientAgreementRead:
    patient_id = body.get("patient_id")
    if not patient_id:
        raise HTTPException(status_code=400, detail="patient_id is required")
    agreement = await agreement_service.generate_agreement(
        db=db,
        provider_id=current_user.id,
        patient_id=UUID(str(patient_id)),
        nh_referral_id=body.get("nh_referral_id"),
        payment_type=body.get("payment_type", "medicaid"),
        covered_services=body.get("covered_services"),
        merged_overrides=body.get("merged_fields"),
    )
    return ClientAgreementRead.model_validate(agreement)


@router.get("", response_model=list[ClientAgreementRead])
async def list_agreements(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
    patient_id: UUID | None = None,
) -> list[ClientAgreementRead]:
    q = select(ClientAgreement).where(ClientAgreement.provider_id == current_user.id)
    if patient_id:
        q = q.where(ClientAgreement.patient_id == patient_id)
    result = await db.execute(q.order_by(ClientAgreement.created_at.desc()).limit(200))
    return [ClientAgreementRead.model_validate(a) for a in result.scalars().all()]


@router.get("/{agreement_id}", response_model=ClientAgreementWithHTML)
async def get_agreement(
    agreement_id: UUID,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> ClientAgreementWithHTML:
    result = await db.execute(
        select(ClientAgreement).where(
            ClientAgreement.id == agreement_id,
            ClientAgreement.provider_id == current_user.id,
        )
    )
    agreement = result.scalar_one_or_none()
    if not agreement:
        raise HTTPException(status_code=404, detail="Agreement not found")
    return ClientAgreementWithHTML.model_validate(agreement)


@router.post("/{agreement_id}/sign-doula", response_model=ClientAgreementRead)
async def sign_as_doula(
    agreement_id: UUID,
    body: SignAsDoulaRequest,
    request: Request,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> ClientAgreementRead:
    agreement = await agreement_service.sign_as_doula(
        db=db,
        agreement_id=agreement_id,
        provider_id=current_user.id,
        typed_name=body.typed_name,
        ip=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return ClientAgreementRead.model_validate(agreement)


@router.post("/{agreement_id}/send-signing-link")
async def send_signing_link(
    agreement_id: UUID,
    body: SendSigningLinkRequest,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> dict:
    token = await agreement_service.send_signing_link(
        db=db,
        agreement_id=agreement_id,
        provider_id=current_user.id,
        return_url=body.return_url,
    )
    from app.core.config import settings
    signing_url = f"{settings.FRONTEND_ORIGIN}/sign/{token}"
    return {"signing_url": signing_url, "token": token}


@router.post("/{agreement_id}/void", response_model=ClientAgreementRead)
async def void_agreement(
    agreement_id: UUID,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> ClientAgreementRead:
    agreement = await agreement_service.void_agreement(
        db=db,
        agreement_id=agreement_id,
        provider_id=current_user.id,
    )
    return ClientAgreementRead.model_validate(agreement)


@router.post("/{agreement_id}/end", response_model=ClientAgreementRead)
async def end_agreement(
    agreement_id: UUID,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> ClientAgreementRead:
    agreement = await agreement_service.end_agreement(
        db=db,
        agreement_id=agreement_id,
        provider_id=current_user.id,
    )
    return ClientAgreementRead.model_validate(agreement)


@router.get("/{agreement_id}/pdf")
async def download_pdf(
    agreement_id: UUID,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> Response:
    result = await db.execute(
        select(ClientAgreement).where(
            ClientAgreement.id == agreement_id,
            ClientAgreement.provider_id == current_user.id,
        )
    )
    agreement = result.scalar_one_or_none()
    if not agreement:
        raise HTTPException(status_code=404, detail="Agreement not found")

    pdf_bytes = pdf_service.render_agreement_pdf(agreement)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="agreement-{agreement_id}.pdf"'},
    )
