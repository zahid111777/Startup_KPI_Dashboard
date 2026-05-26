from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime


class MetricCreate(BaseModel):
    month: int
    year: int
    mrr: float
    new_customers: int
    churned_customers: int
    total_customers: int
    cac_spend: float
    operating_expenses: float
    revenue_non_recurring: Optional[float] = None
    cash_in_bank: Optional[float] = None
    new_arr_added: Optional[float] = None
    notes: Optional[str] = None

    @field_validator("month")
    @classmethod
    def validate_month(cls, v):
        if v < 1 or v > 12:
            raise ValueError("Month must be between 1 and 12")
        return v

    @field_validator("churned_customers")
    @classmethod
    def validate_churn(cls, v, info):
        if "total_customers" in info.data and info.data["total_customers"] > 0:
            if v > info.data["total_customers"]:
                raise ValueError("Churn rate cannot exceed total customers")
        return v

    @field_validator("mrr")
    @classmethod
    def validate_mrr(cls, v):
        if v < 0:
            raise ValueError("MRR cannot be negative")
        return v


class MetricUpdate(BaseModel):
    mrr: Optional[float] = None
    new_customers: Optional[int] = None
    churned_customers: Optional[int] = None
    total_customers: Optional[int] = None
    cac_spend: Optional[float] = None
    operating_expenses: Optional[float] = None
    revenue_non_recurring: Optional[float] = None
    cash_in_bank: Optional[float] = None
    new_arr_added: Optional[float] = None
    notes: Optional[str] = None


class MetricResponse(BaseModel):
    id: int
    user_id: int
    month: int
    year: int
    mrr: float
    new_customers: int
    churned_customers: int
    total_customers: int
    cac_spend: float
    operating_expenses: float
    revenue_non_recurring: Optional[float] = None
    cash_in_bank: Optional[float] = None
    new_arr_added: Optional[float] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
