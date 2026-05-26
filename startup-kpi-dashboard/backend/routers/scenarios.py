import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models.user import User
from models.monthly_metric import MonthlyMetric
from models.scenario import Scenario as ScenarioModel
from schemas.scenario import ScenarioCreate, ScenarioResponse
from services.auth_service import get_current_user
from services.scenario_service import compute_scenario, generate_three_scenarios
from services.kpi_calculator_service import compute_all_kpis

router = APIRouter(prefix="/scenarios", tags=["Scenarios"])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_scenario(data: ScenarioCreate, db: Session = Depends(get_db),
                     current_user: User = Depends(get_current_user)):
    # Get current cash
    latest = db.query(MonthlyMetric).filter(
        MonthlyMetric.user_id == current_user.id
    ).order_by(MonthlyMetric.year.desc(), MonthlyMetric.month.desc()).first()

    cash = latest.cash_in_bank if latest and latest.cash_in_bank else 0

    if data.scenario_type == "comparison":
        results = generate_three_scenarios(
            base_mrr=data.base_mrr,
            growth_rate=data.growth_rate_monthly,
            churn_rate=data.churn_rate,
            burn_rate=data.burn_rate,
            cash_in_bank=cash,
        )
    else:
        results = compute_scenario(
            base_mrr=data.base_mrr,
            growth_rate_monthly=data.growth_rate_monthly,
            churn_rate=data.churn_rate,
            burn_rate=data.burn_rate,
            cash_in_bank=cash,
            one_time_expenses=data.one_time_expenses,
        )

    scenario = ScenarioModel(
        user_id=current_user.id,
        name=data.name,
        base_mrr=data.base_mrr,
        growth_rate_monthly=data.growth_rate_monthly,
        churn_rate=data.churn_rate,
        burn_rate=data.burn_rate,
        one_time_expenses=json.dumps(data.one_time_expenses) if data.one_time_expenses else None,
        scenario_type=data.scenario_type,
        results_json=json.dumps(results),
    )
    db.add(scenario)
    db.commit()
    db.refresh(scenario)

    return {
        "id": scenario.id,
        "name": scenario.name,
        "scenario_type": scenario.scenario_type,
        "results": results,
        "created_at": scenario.created_at,
    }


@router.get("")
def list_scenarios(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    scenarios = db.query(ScenarioModel).filter(
        ScenarioModel.user_id == current_user.id
    ).order_by(ScenarioModel.created_at.desc()).all()

    result = []
    for s in scenarios:
        result.append({
            "id": s.id,
            "name": s.name,
            "scenario_type": s.scenario_type,
            "base_mrr": s.base_mrr,
            "growth_rate_monthly": s.growth_rate_monthly,
            "churn_rate": s.churn_rate,
            "burn_rate": s.burn_rate,
            "results": json.loads(s.results_json) if s.results_json else None,
            "created_at": s.created_at,
        })
    return result


@router.delete("/{scenario_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_scenario(scenario_id: int, db: Session = Depends(get_db),
                     current_user: User = Depends(get_current_user)):
    scenario = db.query(ScenarioModel).filter(
        ScenarioModel.id == scenario_id,
        ScenarioModel.user_id == current_user.id,
    ).first()
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")
    db.delete(scenario)
    db.commit()
