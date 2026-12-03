import json
from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.report import Report
from app.models.user import User
from app.services.auth_service import get_current_user
from app.services.encryption import decrypt_bytes, unwrap_dek

router = APIRouter(prefix="/account", tags=["account"])


@router.get("/export")
def export_medical_file_json(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    dek = unwrap_dek(current_user.wrapped_dek)
    reports = db.query(Report).filter(Report.owner_id == current_user.id).all()
    payload = {
        "user": {"email": current_user.email, "role": current_user.role},
        "reports": [
            {
                "id": r.id,
                "report_date": r.report_date.isoformat() if r.report_date else None,
                "report_type": r.report_type,
                "hospital_name": r.hospital_name,
                "doctor_name": r.doctor_name,
                "language": r.language,
                "extracted_data": json.loads(decrypt_bytes(dek, r.encrypted_extracted_data).decode("utf-8")),
            }
            for r in reports
        ],
    }
    return payload


@router.delete("")
def delete_account(
    response: Response,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    db.delete(current_user)
    db.commit()
    response.delete_cookie(key="refresh_token")
    return {"status": "account_deleted"}
