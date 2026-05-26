from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class StartupProfileCreate(BaseModel):
    company_name: str
    industry: Optional[str] = None
    founded_date: Optional[str] = None
    currency: str = "USD"
    business_model: str = "saas"
    funding_stage: str = "pre-seed"
    investor_update_frequency: str = "monthly"


class StartupProfileResponse(BaseModel):
    id: int
    user_id: int
    company_name: str
    industry: Optional[str] = None
    founded_date: Optional[str] = None
    currency: str
    business_model: str
    funding_stage: str
    investor_update_frequency: str
    created_at: datetime

    class Config:
        from_attributes = True
