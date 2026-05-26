from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models.user import User
from models.monthly_metric import MonthlyMetric
from schemas.metric import MetricCreate, MetricUpdate, MetricResponse
from services.auth_service import get_current_user

router = APIRouter(prefix="/metrics", tags=["Metrics"])


@router.post("", response_model=MetricResponse, status_code=status.HTTP_201_CREATED)
def create_metric(data: MetricCreate, db: Session = Depends(get_db),
                   current_user: User = Depends(get_current_user)):
    # Validate minimum required fields
    if data.mrr is None or data.total_customers is None or data.operating_expenses is None:
        raise HTTPException(status_code=400, detail="Please enter at least MRR, customers, and burn rate")

    existing = db.query(MonthlyMetric).filter(
        MonthlyMetric.user_id == current_user.id,
        MonthlyMetric.month == data.month,
        MonthlyMetric.year == data.year,
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Data already exists for {data.year}-{data.month:02d}")

    metric = MonthlyMetric(user_id=current_user.id, **data.model_dump())
    db.add(metric)
    db.commit()
    db.refresh(metric)
    return metric


@router.get("", response_model=List[MetricResponse])
def list_metrics(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(MonthlyMetric).filter(
        MonthlyMetric.user_id == current_user.id
    ).order_by(MonthlyMetric.year, MonthlyMetric.month).all()


@router.get("/{year}/{month}", response_model=MetricResponse)
def get_metric(year: int, month: int, db: Session = Depends(get_db),
               current_user: User = Depends(get_current_user)):
    metric = db.query(MonthlyMetric).filter(
        MonthlyMetric.user_id == current_user.id,
        MonthlyMetric.year == year,
        MonthlyMetric.month == month,
    ).first()
    if not metric:
        raise HTTPException(status_code=404, detail="Metric not found")
    return metric


@router.put("/{metric_id}", response_model=MetricResponse)
def update_metric(metric_id: int, data: MetricUpdate, db: Session = Depends(get_db),
                   current_user: User = Depends(get_current_user)):
    metric = db.query(MonthlyMetric).filter(
        MonthlyMetric.id == metric_id,
        MonthlyMetric.user_id == current_user.id,
    ).first()
    if not metric:
        raise HTTPException(status_code=404, detail="Metric not found")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(metric, key, value)

    db.commit()
    db.refresh(metric)
    return metric


@router.delete("/{metric_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_metric(metric_id: int, db: Session = Depends(get_db),
                   current_user: User = Depends(get_current_user)):
    metric = db.query(MonthlyMetric).filter(
        MonthlyMetric.id == metric_id,
        MonthlyMetric.user_id == current_user.id,
    ).first()
    if not metric:
        raise HTTPException(status_code=404, detail="Metric not found")

    db.delete(metric)
    db.commit()
