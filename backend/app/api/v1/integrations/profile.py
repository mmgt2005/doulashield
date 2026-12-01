from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.oauth_deps import require_scope
from app.dependencies import get_db
from app.models.oauth_access_token import OAuthAccessToken
from app.models.user import User
from app.schemas.integration import MedicaidPlanInNetwork, MeResponse, PcbCertification

router = APIRouter(prefix="/me", tags=["integrations-profile"])


@router.get("", response_model=MeResponse)
async def get_me(
    token: OAuthAccessToken = Depends(require_scope("profile:read")),
    db: AsyncSession = Depends(get_db),
) -> MeResponse:
    result = await db.execute(select(User).where(User.id == token.user_id))
    user = result.scalar_one_or_none()

    if not user:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    pcb = PcbCertification(
        number=user.pcb_cert_number if hasattr(user, "pcb_cert_number") else None,
        expires_on=None,
        status="unknown",
    )

    plans: list[MedicaidPlanInNetwork] = []

    return MeResponse(
        doulashield_doula_id=str(user.id),
        name=user.full_name or user.email,
        pcb_certification=pcb,
        medicaid_enrolled=getattr(user, "medicaid_enrolled", False) or False,
        npi_checked=bool(getattr(user, "npi", None)),
        medicaid_plans_in_network=plans,
    )
