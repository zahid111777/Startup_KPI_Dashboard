from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.monthly_metric import MonthlyMetric
from models.startup_profile import StartupProfile
from schemas.llm import QARequest
from services.auth_service import get_current_user
from services.kpi_calculator_service import compute_all_kpis
from services.threshold_service import check_thresholds
from services.insight_service import generate_health_check, generate_investor_update, answer_qa
from services.scenario_service import generate_three_scenarios

router = APIRouter(prefix="/insights", tags=["AI Insights"])


@router.post("/health-check")
def health_check(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    metrics = db.query(MonthlyMetric).filter(
        MonthlyMetric.user_id == current_user.id
    ).order_by(MonthlyMetric.year, MonthlyMetric.month).all()

    if not metrics:
        raise HTTPException(status_code=404, detail="No metrics found")

    kpis = compute_all_kpis(metrics)
    alerts = check_thresholds(kpis)

    result = generate_health_check(kpis, alerts, user_provider=current_user.preferred_provider)
    return result


@router.post("/investor-update")
def investor_update(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    metrics = db.query(MonthlyMetric).filter(
        MonthlyMetric.user_id == current_user.id
    ).order_by(MonthlyMetric.year, MonthlyMetric.month).all()

    if not metrics:
        raise HTTPException(status_code=404, detail="No metrics found")

    kpis = compute_all_kpis(metrics)

    profile = db.query(StartupProfile).filter(StartupProfile.user_id == current_user.id).first()
    profile_dict = None
    if profile:
        profile_dict = {
            "company_name": profile.company_name,
            "funding_stage": profile.funding_stage,
            "business_model": profile.business_model,
        }

    current = kpis.get("current", {})
    scenarios = None
    if current.get("mrr") and current.get("churn_rate") is not None:
        try:
            scenarios = generate_three_scenarios(
                base_mrr=current["mrr"],
                growth_rate=current.get("mom_growth_rate", 5),
                churn_rate=current.get("churn_rate", 5),
                burn_rate=current.get("burn_rate", 0),
                cash_in_bank=current.get("cash_in_bank") or 0,
            )
        except Exception:
            pass

    result = generate_investor_update(kpis, profile_dict, scenarios,
                                       user_provider=current_user.preferred_provider)
    return result


@router.post("/qa")
def qa(request: QARequest, db: Session = Depends(get_db),
       current_user: User = Depends(get_current_user)):
    metrics = db.query(MonthlyMetric).filter(
        MonthlyMetric.user_id == current_user.id
    ).order_by(MonthlyMetric.year, MonthlyMetric.month).all()

    if not metrics:
        raise HTTPException(status_code=404, detail="No metrics found")

    kpis = compute_all_kpis(metrics)
    result = answer_qa(request.question, kpis, user_provider=current_user.preferred_provider)
    return result
