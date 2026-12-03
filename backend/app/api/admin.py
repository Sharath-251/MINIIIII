from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.doctor_profile import DoctorProfile
from app.models.user import User
from app.services.auth_service import require_admin

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/doctors/pending")
def list_pending_doctors(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(DoctorProfile, User)
        .join(User, DoctorProfile.user_id == User.id)
        .filter(DoctorProfile.verification_status == "pending")
        .all()
    )
    return [
        {
            "doctor_profile_id": prof.id,
            "user_id": user.id,
            "email": user.email,
            "registration_number": prof.registration_number,
            "specialization": prof.specialization,
            "hospital": prof.hospital,
            "verification_status": prof.verification_status,
        }
        for prof, user in rows
    ]


@router.post("/doctors/{doctor_user_id}/approve")
def approve_doctor(
    doctor_user_id: int,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    prof = db.query(DoctorProfile).filter(DoctorProfile.user_id == doctor_user_id).first()
    if not prof:
        raise HTTPException(status_code=404, detail="Doctor profile not found.")
    prof.verification_status = "approved"
    db.commit()
    return {"status": "approved", "doctor_user_id": doctor_user_id}


@router.post("/doctors/{doctor_user_id}/reject")
def reject_doctor(
    doctor_user_id: int,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    prof = db.query(DoctorProfile).filter(DoctorProfile.user_id == doctor_user_id).first()
    if not prof:
        raise HTTPException(status_code=404, detail="Doctor profile not found.")
    prof.verification_status = "rejected"
    db.commit()
    return {"status": "rejected", "doctor_user_id": doctor_user_id}
