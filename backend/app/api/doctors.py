from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.doctor_profile import DoctorProfile
from app.models.user import User
from app.services.auth_service import (
    create_access_token,
    create_refresh_token,
    hash_password,
    require_doctor,
)
from app.services.encryption import generate_user_dek, wrap_dek

router = APIRouter(prefix="/doctors", tags=["doctors"])


class DoctorRegisterRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=8, max_length=128)
    registration_number: str = Field(..., min_length=2, max_length=100)
    specialization: str = Field(..., min_length=2, max_length=120)
    hospital: str = Field(..., min_length=2, max_length=200)


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_doctor(
    body: DoctorRegisterRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    email = body.email.strip().lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=409, detail="Email is already registered.")

    dek = generate_user_dek()
    user = User(
        email=email,
        password_hash=hash_password(body.password),
        role="doctor",
        wrapped_dek=wrap_dek(dek),
    )
    db.add(user)
    db.flush()

    profile = DoctorProfile(
        user_id=user.id,
        registration_number=body.registration_number.strip(),
        specialization=body.specialization.strip(),
        hospital=body.hospital.strip(),
        verification_status="pending",
    )
    db.add(profile)
    db.commit()
    db.refresh(user)

    access_token = create_access_token(user.id, user.role)
    refresh_token = create_refresh_token(user.id)
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        samesite="lax",
        max_age=7 * 24 * 3600,
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {"id": user.id, "email": user.email, "role": user.role},
        "verification_status": "pending",
    }


@router.get("/me/status")
def doctor_status(
    current_user: User = Depends(require_doctor),
    db: Session = Depends(get_db),
):
    profile = db.query(DoctorProfile).filter(DoctorProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Doctor profile not found.")
    return {
        "verification_status": profile.verification_status,
        "specialization": profile.specialization,
        "hospital": profile.hospital,
    }
