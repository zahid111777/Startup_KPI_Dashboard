from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="founder")  # founder | admin
    preferred_provider = Column(String, default="groq")
    encrypted_groq_key = Column(String, nullable=True)
    encrypted_openrouter_key = Column(String, nullable=True)
    encrypted_openai_key = Column(String, nullable=True)
    encrypted_gemini_key = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    startup_profile = relationship("StartupProfile", back_populates="user", uselist=False)
    monthly_metrics = relationship("MonthlyMetric", back_populates="user")
    customer_cohorts = relationship("CustomerCohort", back_populates="user")
    scenarios = relationship("Scenario", back_populates="user")
