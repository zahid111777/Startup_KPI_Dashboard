from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.monthly_metric import MonthlyMetric
from services.auth_service import get_current_user
from services.kpi_calculator_service import compute_all_kpis, compute_health_score
from services.forecast_service import generate_forecast
from services.threshold_service import check_thresholds

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/kpis")
def get_kpis(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    metrics = db.query(MonthlyMetric).filter(
        MonthlyMetric.user_id == current_user.id
    ).order_by(MonthlyMetric.year, MonthlyMetric.month).all()

    if not metrics:
        raise HTTPException(status_code=404, detail="No metrics found. Add monthly data first.")

    kpis = compute_all_kpis(metrics)
    # Remove non-serializable lookup
    kpis.pop("lookup", None)
    return kpis


@router.get("/trends")
def get_trends(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    metrics = db.query(MonthlyMetric).filter(
        MonthlyMetric.user_id == current_user.id
    ).order_by(MonthlyMetric.year, MonthlyMetric.month).all()

    if not metrics:
        raise HTTPException(status_code=404, detail="No metrics found")

    kpis = compute_all_kpis(metrics)
    monthly = kpis.get("monthly", [])

    return {
        "mrr_data": [{"period": f"{m['year']}-{m['month']:02d}", "mrr": m["mrr"], "arr": m["arr"]} for m in monthly],
        "growth_data": [{"period": f"{m['year']}-{m['month']:02d}", "growth_rate": m["mom_growth_rate"]} for m in monthly],
        "churn_data": [{"period": f"{m['year']}-{m['month']:02d}", "churn_rate": m["churn_rate"]} for m in monthly],
        "burn_data": [{"period": f"{m['year']}-{m['month']:02d}", "burn_rate": m["burn_rate"], "revenue": m["total_revenue"]} for m in monthly],
        "cac_ltv_data": [{"period": f"{m['year']}-{m['month']:02d}", "cac": m["cac"], "ltv": m["ltv"], "ratio": m["ltv_cac_ratio"]} for m in monthly],
        "trends": kpis.get("trends", {}),
    }


@router.get("/runway")
def get_runway(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    metrics = db.query(MonthlyMetric).filter(
        MonthlyMetric.user_id == current_user.id
    ).order_by(MonthlyMetric.year, MonthlyMetric.month).all()

    if not metrics:
        raise HTTPException(status_code=404, detail="No metrics found")

    kpis = compute_all_kpis(metrics)
    monthly = kpis.get("monthly", [])
    current = kpis.get("current", {})

    mrr_values = [m["mrr"] for m in monthly]
    burn_values = [m["burn_rate"] for m in monthly]
    cash = current.get("cash_in_bank") or 0

    forecast = generate_forecast(mrr_values, burn_values, cash)

    return {
        "current_runway": current.get("runway_months"),
        "cash_in_bank": cash,
        "avg_burn": sum(burn_values[-3:]) / len(burn_values[-3:]) if burn_values else 0,
        "forecast": forecast,
    }


@router.get("/health-score")
def get_health_score(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    metrics = db.query(MonthlyMetric).filter(
        MonthlyMetric.user_id == current_user.id
    ).order_by(MonthlyMetric.year, MonthlyMetric.month).all()

    if not metrics:
        return {"score": 0, "status": "No data"}

    kpis = compute_all_kpis(metrics)
    score = compute_health_score(kpis)

    if score >= 80:
        status_text = "Excellent"
    elif score >= 60:
        status_text = "Good"
    elif score >= 40:
        status_text = "Fair"
    elif score >= 20:
        status_text = "Concerning"
    else:
        status_text = "Critical"

    return {"score": score, "status": status_text}


@router.get("/thresholds")
def get_thresholds(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    metrics = db.query(MonthlyMetric).filter(
        MonthlyMetric.user_id == current_user.id
    ).order_by(MonthlyMetric.year, MonthlyMetric.month).all()

    if not metrics:
        return {"alerts": []}

    kpis = compute_all_kpis(metrics)
    alerts = check_thresholds(kpis)
    return {"alerts": alerts}
