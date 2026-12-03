from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.models.access_grant import AccessGrant
from app.models.doctor_profile import DoctorProfile


def has_access(db: Session, doctor_id: int, report_id: int) -> bool:
    """Central access check: approved doctor + active, non-revoked, non-expired grant."""
    profile = db.query(DoctorProfile).filter(DoctorProfile.user_id == doctor_id).first()
    if not profile or profile.verification_status != "approved":
        return False

    now = datetime.now(timezone.utc)
    grants = (
        db.query(AccessGrant)
        .filter(
            AccessGrant.doctor_id == doctor_id,
            AccessGrant.report_id == report_id,
            AccessGrant.revoked.is_(False),
        )
        .all()
    )
    for g in grants:
        exp = g.expires_at if g.expires_at.tzinfo else g.expires_at.replace(tzinfo=timezone.utc)
        if exp > now:
            return True
    return False
