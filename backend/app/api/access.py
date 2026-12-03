from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.access_grant import AccessGrant
from app.models.doctor_profile import DoctorProfile
from app.models.report import Report
from app.models.user import User
from app.services.auth_service import require_patient

router = APIRouter(prefix="/access", tags=["access"])


@router.get("/doctors/search")
def search_approved_doctors(
    q: str = Query(default=""),
    _: User = Depends(require_patient),
    db: Session = Depends(get_db),
):
    """Search approved doctors by specialization, hospital, or email."""
    query = (
        db.query(DoctorProfile, User)
        .join(User, DoctorProfile.user_id == User.id)
        .filter(DoctorProfile.verification_status == "approved")
    )
    if q.strip():
        like = f"%{q.strip()}%"
        query = query.filter(
            DoctorProfile.specialization.ilike(like)
            | DoctorProfile.hospital.ilike(like)
            | User.email.ilike(like)
        )
    return [
        {
            "doctor_id": user.id,
            "email": user.email,
            "specialization": prof.specialization,
            "hospital": prof.hospital,
        }
        for prof, user in query.all()
    ]


class CreateGrantRequest(BaseModel):
    doctor_id: int
    report_ids: list[int]
    expires_in_hours: int = 72


@router.post("/grants")
def create_grants(
    body: CreateGrantRequest,
    current_user: User = Depends(require_patient),
    db: Session = Depends(get_db),
):
    prof = (
        db.query(DoctorProfile)
        .filter(
            DoctorProfile.user_id == body.doctor_id,
            DoctorProfile.verification_status == "approved",
        )
        .first()
    )
    if not prof:
        raise HTTPException(status_code=400, detail="Doctor is not approved.")

    owned = (
        db.query(Report)
        .filter(Report.owner_id == current_user.id, Report.id.in_(body.report_ids))
        .all()
    )
    if len(owned) != len(set(body.report_ids)):
        raise HTTPException(status_code=403, detail="One or more reports do not belong to you.")

    expires_at = datetime.now(timezone.utc) + timedelta(hours=body.expires_in_hours)
    created_ids = []
    for rid in set(body.report_ids):
        grant = AccessGrant(
            patient_id=current_user.id,
            doctor_id=body.doctor_id,
            report_id=rid,
            expires_at=expires_at,
            revoked=False,
        )
        db.add(grant)
        db.flush()
        created_ids.append(grant.id)
    db.commit()
    return {"grant_ids": created_ids, "expires_at": expires_at.isoformat()}


@router.get("/grants")
def list_grants(
    current_user: User = Depends(require_patient),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(AccessGrant)
        .filter(AccessGrant.patient_id == current_user.id)
        .order_by(AccessGrant.created_at.desc())
        .all()
    )
    return [
        {
            "id": g.id,
            "doctor_id": g.doctor_id,
            "report_id": g.report_id,
            "expires_at": g.expires_at.isoformat(),
            "revoked": g.revoked,
        }
        for g in rows
    ]


@router.delete("/grants/{grant_id}")
def revoke_grant(
    grant_id: int,
    current_user: User = Depends(require_patient),
    db: Session = Depends(get_db),
):
    grant = db.get(AccessGrant, grant_id)
    if not grant or grant.patient_id != current_user.id:
        raise HTTPException(status_code=404, detail="Access grant not found.")
    grant.revoked = True
    db.commit()
    return {"status": "revoked", "id": grant_id}
