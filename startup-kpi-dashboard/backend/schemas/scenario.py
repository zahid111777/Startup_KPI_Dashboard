from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class ScenarioCreate(BaseModel):
    name: str
    base_mrr: float
    growth_rate_monthly: float
    churn_rate: float
    burn_rate: float
    one_time_expenses: Optional[List[dict]] = None
    scenario_type: str = "custom"


class ScenarioResponse(BaseModel):
    id: int
    user_id: int
    name: str
    base_mrr: float
    growth_rate_monthly: float
    churn_rate: float
    burn_rate: float
    one_time_expenses: Optional[List[dict]] = None
    scenario_type: str
    results_json: Optional[dict] = None
    created_at: datetime

    class Config:
        from_attributes = True
