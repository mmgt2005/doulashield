"""Public (no auth required) agreement signing endpoints."""
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db
from app.schemas.agreement import (
    OtpVerifyRequest,
    SignatureSubmit,
    SigningPageResponse,
    SigningSessionRequest,
    SigningSessionResponse,
)
from app.services import agreement_service

router = APIRouter(prefix="/sign", tags=["sign"])


@router.get("/{token}", response_model=SigningPageResponse)
async def get_signing_page(
    token: str,
    db: AsyncSession = Depends(get_db),
) -> SigningPageResponse:
    return await agreement_service.get_signing_page(db=db, token_raw=token)


@router.post("/{token}/session", response_model=SigningSessionResponse)
async def create_signing_session(
    token: str,
    body: SigningSessionRequest,
    db: AsyncSession = Depends(get_db),
) -> SigningSessionResponse:
    body.link_token = token
    return await agreement_service.create_signing_session(db=db, req=body)


@router.post("/{token}/verify-otp")
async def verify_otp(
    token: str,
    body: OtpVerifyRequest,
    db: AsyncSession = Depends(get_db),
) -> dict:
    await agreement_service.verify_otp(db=db, session_token_raw=token, otp_code=body.otp_code)
    return {"verified": True}


@router.post("/{token}/sign", response_model=dict)
async def sign_as_client(
    token: str,
    body: SignatureSubmit,
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> dict:
    agreement = await agreement_service.sign_as_client(
        db=db,
        token_raw=token,
        typed_name=body.typed_name,
        ip=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return {"status": agreement.status, "agreement_id": str(agreement.id)}
