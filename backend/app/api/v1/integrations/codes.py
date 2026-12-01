from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.oauth_deps import require_scope
from app.dependencies import get_db
from app.models.medicaid_plan import MedicaidPlan
from app.models.oauth_access_token import OAuthAccessToken
from app.models.service_code import ServiceCode
from app.schemas.code_list import MedicaidPlanRead, ServiceCodeRead

router = APIRouter(prefix="/codes", tags=["integrations-codes"])


@router.get("/medicaid-plans", response_model=list[MedicaidPlanRead])
async def list_medicaid_plans(
    token: OAuthAccessToken = Depends(require_scope("profile:read")),
    db: AsyncSession = Depends(get_db),
) -> list[MedicaidPlanRead]:
    result = await db.execute(
        select(MedicaidPlan).where(MedicaidPlan.active.is_(True)).order_by(MedicaidPlan.name)
    )
    return [MedicaidPlanRead.model_validate(r) for r in result.scalars().all()]


@router.get("/service-codes", response_model=list[ServiceCodeRead])
async def list_service_codes(
    token: OAuthAccessToken = Depends(require_scope("profile:read")),
    db: AsyncSession = Depends(get_db),
) -> list[ServiceCodeRead]:
    result = await db.execute(
        select(ServiceCode).where(ServiceCode.active.is_(True)).order_by(ServiceCode.code)
    )
    return [ServiceCodeRead.model_validate(r) for r in result.scalars().all()]
