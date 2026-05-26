from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from services.auth_service import require_role

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/stats")
def platform_stats(db: Session = Depends(get_db),
                    current_user: User = Depends(require_role("admin"))):
    total_users = db.query(User).count()
    active_users = db.query(User).filter(User.is_active == True).count()
    founders = db.query(User).filter(User.role == "founder").count()
    admins = db.query(User).filter(User.role == "admin").count()

    return {
        "total_users": total_users,
        "active_users": active_users,
        "founders": founders,
        "admins": admins,
    }


@router.get("/users")
def list_users(db: Session = Depends(get_db),
               current_user: User = Depends(require_role("admin"))):
    users = db.query(User).all()
    return [
        {
            "id": u.id,
            "full_name": u.full_name,
            "email": u.email,
            "role": u.role,
            "is_active": u.is_active,
            "created_at": u.created_at,
        }
        for u in users
    ]


@router.put("/users/{user_id}/deactivate")
def deactivate_user(user_id: int, db: Session = Depends(get_db),
                     current_user: User = Depends(require_role("admin"))):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot deactivate yourself")

    user.is_active = False
    db.commit()
    return {"status": "deactivated", "user_id": user_id}
