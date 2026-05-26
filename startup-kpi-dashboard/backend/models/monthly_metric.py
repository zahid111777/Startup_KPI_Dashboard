from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database import Base


class MonthlyMetric(Base):
    __tablename__ = "monthly_metrics"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    month = Column(Integer, nullable=False)
    year = Column(Integer, nullable=False)
    mrr = Column(Float, nullable=False)
    new_customers = Column(Integer, nullable=False)
    churned_customers = Column(Integer, nullable=False)
    total_customers = Column(Integer, nullable=False)
    cac_spend = Column(Float, nullable=False)
    operating_expenses = Column(Float, nullable=False)
    revenue_non_recurring = Column(Float, nullable=True)
    cash_in_bank = Column(Float, nullable=True)
    new_arr_added = Column(Float, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    __table_args__ = (UniqueConstraint("user_id", "month", "year", name="uq_user_month_year"),)

    user = relationship("User", back_populates="monthly_metrics")
