import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models.user import User
from models.customer_cohort import CustomerCohort
from schemas.cohort import CohortCreate, CohortResponse
from services.auth_service import get_current_user
from services.cohort_service import build_cohort_matrix

router = APIRouter(tags=["Cohorts"])


@router.post("/cohorts", status_code=201)
def create_cohort(data: CohortCreate, db: Session = Depends(get_db),
                   current_user: User = Depends(get_current_user)):
    cohort = CustomerCohort(
        user_id=current_user.id,
        cohort_month=data.cohort_month,
        cohort_size=data.cohort_size,
        retention_by_month=json.dumps(data.retention_by_month),
    )
    db.add(cohort)
    db.commit()
    db.refresh(cohort)

    return {
        "id": cohort.id,
        "cohort_month": cohort.cohort_month,
        "cohort_size": cohort.cohort_size,
        "retention_by_month": data.retention_by_month,
        "created_at": cohort.created_at,
    }


@router.get("/cohorts")
def get_cohorts(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    cohorts = db.query(CustomerCohort).filter(
        CustomerCohort.user_id == current_user.id
    ).order_by(CustomerCohort.cohort_month).all()

    return build_cohort_matrix(cohorts)
