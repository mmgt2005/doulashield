from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.dependencies import get_db
from app.models.service_code import ServiceCode
from app.schemas.code_list import ServiceCodeRead

router = APIRouter(prefix="/codes", tags=["codes"])


@router.get("/services", response_model=list[ServiceCodeRead])
async def list_services(db: AsyncSession = Depends(get_db)) -> list[ServiceCodeRead]:
    result = await db.execute(
        select(ServiceCode).where(ServiceCode.active.is_(True)).order_by(ServiceCode.code)
    )
    return [ServiceCodeRead.model_validate(r) for r in result.scalars().all()]
