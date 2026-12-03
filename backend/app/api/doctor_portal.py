import json
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.access_grant import AccessGrant
from app.models.doctor_access_log import DoctorAccessLog
from app.models.doctor_note import DoctorNote
from app.models.report import Report
from app.models.user import User
from app.services.access_service import has_access
from app.services.auth_service import require_approved_doctor, require_patient
from app.services.encryption import decrypt_bytes, encrypt_bytes, unwrap_dek

router = APIRouter(tags=["doctor-portal"])


@router.get("/doctor/patients")
def list_granted_patients(
    current_user: User = Depends(require_approved_doctor),
    db: Session = Depends(get_db),
):
    grants = (
        db.query(AccessGrant)
        .filter(AccessGrant.doctor_id == current_user.id, AccessGrant.revoked.is_(False))
        .all()
    )
    active_by_patient: dict[int, list[int]] = {}
    for g in grants:
        if has_access(db, current_user.id, g.report_id):
            active_by_patient.setdefault(g.patient_id, []).append(g.report_id)

    results = []
    for pid, rids in active_by_patient.items():
        patient = db.get(User, pid)
        if patient:
            results.append(
                {"patient_id": pid, "email": patient.email, "report_ids": list(set(rids))}
            )
    return results


@router.get("/doctor/reports/{report_id}")
def doctor_view_report(
    report_id: int,
    current_user: User = Depends(require_approved_doctor),
    db: Session = Depends(get_db),
):
    if not has_access(db, current_user.id, report_id):
        raise HTTPException(status_code=403, detail="Access denied or expired.")

    report = db.get(Report, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found.")

    owner = db.get(User, report.owner_id)
    dek = unwrap_dek(owner.wrapped_dek)
    data = json.loads(decrypt_bytes(dek, report.encrypted_extracted_data).decode("utf-8"))

    db.add(DoctorAccessLog(doctor_id=current_user.id, report_id=report_id, action="view_report"))
    db.commit()

    return {
        "id": report.id,
        "report_date": report.report_date.isoformat() if report.report_date else None,
        "report_type": report.report_type,
        "extracted_data": data,
    }


class NoteRequest(BaseModel):
    note: str = Field(..., min_length=1, max_length=4000)


@router.post("/doctor/reports/{report_id}/notes")
def add_doctor_note(
    report_id: int,
    body: NoteRequest,
    current_user: User = Depends(require_approved_doctor),
    db: Session = Depends(get_db),
):
    if not has_access(db, current_user.id, report_id):
        raise HTTPException(status_code=403, detail="Access denied or expired.")

    report = db.get(Report, report_id)
    owner = db.get(User, report.owner_id)
    dek = unwrap_dek(owner.wrapped_dek)
    enc_note = encrypt_bytes(dek, body.note.encode("utf-8"))

    note = DoctorNote(
        doctor_id=current_user.id,
        patient_id=owner.id,
        report_id=report_id,
        encrypted_note=enc_note,
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    return {"id": note.id, "report_id": report_id, "created_at": note.created_at.isoformat()}


@router.get("/reports/{report_id}/notes")
def patient_read_notes(
    report_id: int,
    current_user: User = Depends(require_patient),
    db: Session = Depends(get_db),
):
    report = db.get(Report, report_id)
    if not report or report.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Report not found.")
    dek = unwrap_dek(current_user.wrapped_dek)
    notes = db.query(DoctorNote).filter(DoctorNote.report_id == report_id).all()
    return [
        {
            "id": n.id,
            "doctor_id": n.doctor_id,
            "note": decrypt_bytes(dek, n.encrypted_note).decode("utf-8"),
            "created_at": n.created_at.isoformat(),
        }
        for n in notes
    ]


@router.get("/reports/{report_id}/doctor-access-log")
def patient_read_doctor_access_log(
    report_id: int,
    current_user: User = Depends(require_patient),
    db: Session = Depends(get_db),
):
    report = db.get(Report, report_id)
    if not report or report.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Report not found.")
    logs = db.query(DoctorAccessLog).filter(DoctorAccessLog.report_id == report_id).all()
    return [
        {
            "id": l.id,
            "doctor_id": l.doctor_id,
            "action": l.action,
            "accessed_at": l.accessed_at.isoformat(),
        }
        for l in logs
    ]
