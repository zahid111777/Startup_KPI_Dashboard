from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.startup_profile import StartupProfile
from schemas.startup import StartupProfileCreate, StartupProfileResponse
from schemas.llm import ProviderUpdate
from services.auth_service import get_current_user
from services.llm_service import get_provider_status, call_llm
from services.encryption_service import encrypt_value

router = APIRouter(prefix="/settings", tags=["Settings"])


@router.get("/providers")
def provider_status(current_user: User = Depends(get_current_user)):
    return get_provider_status()


@router.put("/providers")
def update_provider(data: ProviderUpdate, db: Session = Depends(get_db),
                     current_user: User = Depends(get_current_user)):
    encrypted_key = encrypt_value(data.api_key)

    provider_field_map = {
        "groq": "encrypted_groq_key",
        "openrouter": "encrypted_openrouter_key",
        "openai": "encrypted_openai_key",
        "gemini": "encrypted_gemini_key",
    }

    field = provider_field_map.get(data.provider)
    if not field:
        raise HTTPException(status_code=400, detail="Unknown provider")

    setattr(current_user, field, encrypted_key)
    current_user.preferred_provider = data.provider
    db.commit()
    return {"status": "updated", "provider": data.provider}


@router.post("/providers/test")
def test_provider(current_user: User = Depends(get_current_user)):
    try:
        result = call_llm("You are a test assistant.", "Say hello in one word.",
                          preferred_provider=current_user.preferred_provider)
        return {"status": "success", "provider": result["provider"], "model": result["model"]}
    except Exception as e:
        return {"status": "error", "message": str(e)}


@router.put("/profile", response_model=StartupProfileResponse)
def update_profile(data: StartupProfileCreate, db: Session = Depends(get_db),
                    current_user: User = Depends(get_current_user)):
    profile = db.query(StartupProfile).filter(StartupProfile.user_id == current_user.id).first()
    if profile:
        for key, value in data.model_dump().items():
            setattr(profile, key, value)
    else:
        profile = StartupProfile(user_id=current_user.id, **data.model_dump())
        db.add(profile)

    db.commit()
    db.refresh(profile)
    return profile


@router.get("/profile", response_model=StartupProfileResponse)
def get_profile(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    profile = db.query(StartupProfile).filter(StartupProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="No startup profile found")
    return profile
