from datetime import date
from typing import List, Optional

from pydantic import BaseModel


class PcbCertification(BaseModel):
    number: Optional[str] = None
    expires_on: Optional[date] = None
    status: str


class MedicaidPlanInNetwork(BaseModel):
    code: str
    name: str


class MeResponse(BaseModel):
    doulashield_doula_id: str
    name: str
    pcb_certification: PcbCertification
    medicaid_enrolled: bool
    npi_checked: bool
    medicaid_plans_in_network: List[MedicaidPlanInNetwork]
