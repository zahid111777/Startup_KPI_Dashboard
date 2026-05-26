from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class CohortCreate(BaseModel):
    cohort_month: str  # "2026-01"
    cohort_size: int
    retention_by_month: List[float]  # [100, 85, 72, 65, ...]


class CohortResponse(BaseModel):
    id: int
    user_id: int
    cohort_month: str
    cohort_size: int
    retention_by_month: List[float]
    created_at: datetime

    class Config:
        from_attributes = True
