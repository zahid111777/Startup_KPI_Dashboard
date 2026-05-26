from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database import Base


class StartupProfile(Base):
    __tablename__ = "startup_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    company_name = Column(String, nullable=False)
    industry = Column(String, nullable=True)
    founded_date = Column(String, nullable=True)
    currency = Column(String, default="USD")
    business_model = Column(String, default="saas")  # saas|marketplace|ecommerce|services|other
    funding_stage = Column(String, default="pre-seed")  # pre-seed|seed|series-a|series-b|bootstrapped
    investor_update_frequency = Column(String, default="monthly")  # monthly|quarterly
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="startup_profile")
