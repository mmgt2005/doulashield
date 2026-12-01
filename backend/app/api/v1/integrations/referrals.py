from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.oauth_deps import require_scope
from app.dependencies import get_db
from app.models.oauth_access_token import OAuthAccessToken
from app.schemas.agreement import AgreementSummaryResponse
from app.schemas.referral import (
    MedicaidCardUploadRequest,
    MedicaidCardUploadResponse,
    MedicaidFieldsSubmit,
    ReferralCreate,
    ReferralRead,
)
from app.services import referral_service

router = APIRouter(prefix="/referrals", tags=["integrations-referrals"])


@router.post("", response_model=ReferralRead, status_code=status.HTTP_201_CREATED)
async def create_referral(
    body: ReferralCreate,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    token: OAuthAccessToken = Depends(require_scope("referrals:write")),
    db: AsyncSession = Depends(get_db),
) -> ReferralRead:
    if not idempotency_key:
        raise HTTPException(status_code=400, detail="Idempotency-Key header is required")
    referral = await referral_service.create_referral(
        db=db,
        provider_id=token.user_id,
        body=body,
        idempotency_key=idempotency_key,
    )
    return ReferralRead.model_validate(referral)


@router.get("/{nurturher_referral_id}", response_model=ReferralRead)
async def get_referral(
    nurturher_referral_id: str,
    token: OAuthAccessToken = Depends(require_scope("referrals:read")),
    db: AsyncSession = Depends(get_db),
) -> ReferralRead:
    referral = await referral_service.get_referral(
        db=db,
        nurturher_referral_id=nurturher_referral_id,
        provider_id=token.user_id,
    )
    return ReferralRead.model_validate(referral)


@router.post("/{nurturher_referral_id}/medicaid-card-upload-url", response_model=MedicaidCardUploadResponse)
async def get_medicaid_card_upload_url(
    nurturher_referral_id: str,
    body: MedicaidCardUploadRequest,
    token: OAuthAccessToken = Depends(require_scope("referrals:write")),
    db: AsyncSession = Depends(get_db),
) -> MedicaidCardUploadResponse:
    return await referral_service.get_medicaid_card_upload_url(
        db=db,
        nurturher_referral_id=nurturher_referral_id,
        provider_id=token.user_id,
        document_type=body.document_type,
    )


@router.get("/{nurturher_referral_id}/agreement-summary", response_model=AgreementSummaryResponse)
async def get_agreement_summary(
    nurturher_referral_id: str,
    token: OAuthAccessToken = Depends(require_scope("referrals:read")),
    db: AsyncSession = Depends(get_db),
) -> AgreementSummaryResponse:
    return await referral_service.get_agreement_summary(
        db=db,
        nurturher_referral_id=nurturher_referral_id,
        provider_id=token.user_id,
    )
