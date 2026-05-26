from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database import Base


class Scenario(Base):
    __tablename__ = "scenarios"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    base_mrr = Column(Float, nullable=False)
    growth_rate_monthly = Column(Float, nullable=False)
    churn_rate = Column(Float, nullable=False)
    burn_rate = Column(Float, nullable=False)
    one_time_expenses = Column(Text, nullable=True)  # JSON array
    scenario_type = Column(String, default="custom")  # optimistic|realistic|pessimistic|custom
    results_json = Column(Text, nullable=True)  # computed results
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="scenarios")
