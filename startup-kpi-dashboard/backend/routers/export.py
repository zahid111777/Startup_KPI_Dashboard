import json
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.monthly_metric import MonthlyMetric
from models.startup_profile import StartupProfile
from models.customer_cohort import CustomerCohort
from services.auth_service import get_current_user
from services.kpi_calculator_service import compute_all_kpis
from services.threshold_service import check_thresholds
from services.insight_service import generate_investor_update
from services.scenario_service import generate_three_scenarios
from services.cohort_service import build_cohort_matrix
from services.report_service import generate_investor_pdf

router = APIRouter(prefix="/export", tags=["Export"])


@router.get("/investor-pdf")
def export_investor_pdf(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    metrics = db.query(MonthlyMetric).filter(
        MonthlyMetric.user_id == current_user.id
    ).order_by(MonthlyMetric.year, MonthlyMetric.month).all()

    if not metrics:
        raise HTTPException(status_code=404, detail="No metrics found")

    kpis = compute_all_kpis(metrics)
    alerts = check_thresholds(kpis)

    # Get profile
    profile = db.query(StartupProfile).filter(StartupProfile.user_id == current_user.id).first()
    company_name = profile.company_name if profile else "Startup"
    profile_dict = None
    if profile:
        profile_dict = {
            "company_name": profile.company_name,
            "funding_stage": profile.funding_stage,
            "business_model": profile.business_model,
        }

    # Current period
    current = kpis.get("current", {})
    period = f"{current.get('year', '')}-{current.get('month', 0):02d}" if current else "Current"

    # Generate narrative
    try:
        narrative_result = generate_investor_update(kpis, profile_dict, None,
                                                     user_provider=current_user.preferred_provider)
        narrative = narrative_result.get("content", "AI narrative unavailable.")
    except Exception:
        narrative = "AI narrative generation was unavailable. Please review the metrics below."

    # Scenarios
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

    # Cohort data
    cohorts = db.query(CustomerCohort).filter(CustomerCohort.user_id == current_user.id).all()
    cohort_data = build_cohort_matrix(cohorts) if cohorts else None

    # Generate PDF
    pdf_buffer = generate_investor_pdf(
        company_name=company_name,
        period=period,
        kpis=kpis,
        narrative=narrative,
        alerts=alerts,
        scenarios=scenarios,
        cohort_data=cohort_data,
    )

    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={company_name}_Investor_Update_{period}.pdf"}
    )
