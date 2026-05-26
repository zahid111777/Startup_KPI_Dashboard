"""
Seed script — creates two demo accounts with full data so the dashboard
can be demonstrated immediately without registering new users.

Run once (from the backend folder with the venv active):
    python seed.py

Idempotent — safe to run multiple times; will skip if users already exist.
"""

import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal, engine, Base
from models.user import User
from models.startup_profile import StartupProfile
from models.monthly_metric import MonthlyMetric
from models.customer_cohort import CustomerCohort
from models.scenario import Scenario
from services.auth_service import hash_password

# ── ensure tables exist ────────────────────────────────────────────────────────
Base.metadata.create_all(bind=engine)

# ── Demo credentials ───────────────────────────────────────────────────────────
ADMIN = {
    "full_name": "Usman Tariq",
    "email": "usman.tariq@kpidash.com",
    "password": "Admin@1234",
    "role": "admin",
}

FOUNDER = {
    "full_name": "Bilal Ahmed",
    "email": "bilal.ahmed@techwave.pk",
    "password": "Bilal@1234",
    "role": "founder",
}

# ── Monthly metrics: May 2025 → April 2026 (12 months) ────────────────────────
# Realistic SaaS growth for an early-stage B2B startup (USD)
METRICS = [
    # month, year, mrr,  new_cust, churned, total_cust, cac_spend, opex,    cash_in_bank
    (5,  2025, 7_800,  10,  1, 38,  2_800, 11_500, 148_000),
    (6,  2025, 8_500,  13,  2, 49,  3_100, 11_800, 136_500),
    (7,  2025, 9_400,  15,  1, 63,  3_400, 12_000, 124_200),
    (8,  2025, 10_200, 14,  2, 75,  3_600, 12_300, 111_800),
    (9,  2025, 11_100, 16,  2, 89,  3_900, 12_500,  99_300),
    (10, 2025, 12_300, 18,  1, 106, 4_200, 12_700,  89_100),
    (11, 2025, 13_500, 20,  3, 123, 4_500, 13_000,  77_400),
    (12, 2025, 14_800, 22,  2, 143, 4_800, 14_200,  66_800),
    (1,  2026, 16_200, 24,  3, 164, 5_100, 14_500,  55_900),
    (2,  2026, 17_600, 26,  2, 188, 5_400, 14_800,  44_200),
    (3,  2026, 19_100, 28,  3, 213, 5_700, 15_100,  32_700),
    (4,  2026, 20_800, 30,  3, 240, 6_000, 15_500,  21_400),
]

# ── Cohorts: 6 months, retention % by period ─────────────────────────────────
COHORTS = [
    ("2025-11", 22,  [100, 86, 73, 64, 57, 52]),
    ("2025-12", 26,  [100, 88, 75, 67, 60]),
    ("2026-01", 24,  [100, 85, 71, 63]),
    ("2026-02", 28,  [100, 87, 74]),
    ("2026-03", 30,  [100, 89]),
    ("2026-04", 32,  [100]),
]

# ── Scenarios ─────────────────────────────────────────────────────────────────
SCENARIOS = [
    {
        "name": "Optimistic — Aggressive Growth",
        "base_mrr": 20_800.0,
        "growth_rate_monthly": 0.12,
        "churn_rate": 0.015,
        "burn_rate": 15_500.0,
        "one_time_expenses": json.dumps([]),
        "scenario_type": "optimistic",
    },
    {
        "name": "Realistic — Steady State",
        "base_mrr": 20_800.0,
        "growth_rate_monthly": 0.08,
        "churn_rate": 0.025,
        "burn_rate": 15_500.0,
        "one_time_expenses": json.dumps([]),
        "scenario_type": "realistic",
    },
    {
        "name": "Pessimistic — Market Downturn",
        "base_mrr": 20_800.0,
        "growth_rate_monthly": 0.03,
        "churn_rate": 0.05,
        "burn_rate": 16_000.0,
        "one_time_expenses": json.dumps([5_000, 3_000]),
        "scenario_type": "pessimistic",
    },
]


def seed():
    db = SessionLocal()
    try:
        # ── Admin user ─────────────────────────────────────────────────────────
        if not db.query(User).filter(User.email == ADMIN["email"]).first():
            admin_user = User(
                full_name=ADMIN["full_name"],
                email=ADMIN["email"],
                hashed_password=hash_password(ADMIN["password"]),
                role=ADMIN["role"],
                is_active=True,
            )
            db.add(admin_user)
            db.commit()
            db.refresh(admin_user)
            print(f"[✓] Admin created  → {ADMIN['email']}")
        else:
            print(f"[–] Admin already exists ({ADMIN['email']}), skipping.")

        # ── Founder user ───────────────────────────────────────────────────────
        founder_user = db.query(User).filter(User.email == FOUNDER["email"]).first()
        if not founder_user:
            founder_user = User(
                full_name=FOUNDER["full_name"],
                email=FOUNDER["email"],
                hashed_password=hash_password(FOUNDER["password"]),
                role=FOUNDER["role"],
                is_active=True,
            )
            db.add(founder_user)
            db.commit()
            db.refresh(founder_user)
            print(f"[✓] Founder created → {FOUNDER['email']}")
        else:
            print(f"[–] Founder already exists ({FOUNDER['email']}), skipping.")
            return  # skip data seeding if user already present

        uid = founder_user.id

        # ── Startup profile ────────────────────────────────────────────────────
        if not db.query(StartupProfile).filter(StartupProfile.user_id == uid).first():
            db.add(StartupProfile(
                user_id=uid,
                company_name="TechWave Solutions",
                industry="B2B SaaS",
                founded_date="2024-03-01",
                currency="USD",
                business_model="saas",
                funding_stage="seed",
                investor_update_frequency="monthly",
            ))
            db.commit()
            print("[✓] Startup profile created.")

        # ── Monthly metrics ────────────────────────────────────────────────────
        for (month, year, mrr, new_c, churned, total_c, cac, opex, cash) in METRICS:
            exists = (
                db.query(MonthlyMetric)
                .filter_by(user_id=uid, month=month, year=year)
                .first()
            )
            if not exists:
                db.add(MonthlyMetric(
                    user_id=uid,
                    month=month,
                    year=year,
                    mrr=float(mrr),
                    new_customers=new_c,
                    churned_customers=churned,
                    total_customers=total_c,
                    cac_spend=float(cac),
                    operating_expenses=float(opex),
                    cash_in_bank=float(cash),
                    new_arr_added=float(mrr * 12 * 0.08),
                ))
        db.commit()
        print(f"[✓] {len(METRICS)} months of metrics seeded.")

        # ── Customer cohorts ───────────────────────────────────────────────────
        for (cohort_month, size, retention) in COHORTS:
            if not db.query(CustomerCohort).filter_by(user_id=uid, cohort_month=cohort_month).first():
                db.add(CustomerCohort(
                    user_id=uid,
                    cohort_month=cohort_month,
                    cohort_size=size,
                    retention_by_month=json.dumps(retention),
                ))
        db.commit()
        print(f"[✓] {len(COHORTS)} cohorts seeded.")

        # ── Scenarios ──────────────────────────────────────────────────────────
        for s in SCENARIOS:
            if not db.query(Scenario).filter_by(user_id=uid, name=s["name"]).first():
                db.add(Scenario(
                    user_id=uid,
                    name=s["name"],
                    base_mrr=s["base_mrr"],
                    growth_rate_monthly=s["growth_rate_monthly"],
                    churn_rate=s["churn_rate"],
                    burn_rate=s["burn_rate"],
                    one_time_expenses=s["one_time_expenses"],
                    scenario_type=s["scenario_type"],
                ))
        db.commit()
        print(f"[✓] {len(SCENARIOS)} scenarios seeded.")

        print("\nSeeding complete. Use the credentials below to log in:")
        print(f"  Admin  →  {ADMIN['email']}  /  {ADMIN['password']}")
        print(f"  Founder→  {FOUNDER['email']}  /  {FOUNDER['password']}")

    finally:
        db.close()


if __name__ == "__main__":
    seed()
