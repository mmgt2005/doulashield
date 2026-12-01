from pydantic import BaseModel


class MedicaidPlanRead(BaseModel):
    code: str
    name: str
    active: bool

    class Config:
        from_attributes = True


class ServiceCodeRead(BaseModel):
    code: str
    label: str
    medicaid_covered: bool
    active: bool

    class Config:
        from_attributes = True
