from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database import Base


class CustomerCohort(Base):
    __tablename__ = "customer_cohorts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    cohort_month = Column(String, nullable=False)  # "2026-01"
    cohort_size = Column(Integer, nullable=False)
    retention_by_month = Column(Text, nullable=False)  # JSON array: [100, 85, 72, 65, ...]
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="customer_cohorts")
