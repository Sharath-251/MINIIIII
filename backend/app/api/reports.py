from datetime import date
import json
from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.report import Report
from app.models.stored_file import StoredFile
from app.models.user import User
from app.services.auth_service import get_current_user
from app.services.encryption import decrypt_bytes, encrypt_bytes, unwrap_dek

router = APIRouter(prefix="/reports", tags=["reports"])


def _get_user_dek(user: User) -> bytes:
    if not user.wrapped_dek:
        raise HTTPException(status_code=500, detail="User encryption key missing.")
    return unwrap_dek(user.wrapped_dek)


@router.post("", status_code=status.HTTP_201_CREATED)
async def save_report(
    extracted_data: str = Form(...),
    explanation: str | None = Form(default=None),
    report_date: date | None = Form(default=None),
    report_type: str = Form(default="Lab Report"),
    hospital_name: str | None = Form(default=None),
    doctor_name: str | None = Form(default=None),
    language: str = Form(default="English"),
    file: UploadFile | None = File(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    dek = _get_user_dek(current_user)
    enc_data = encrypt_bytes(dek, extracted_data.encode("utf-8"))
    enc_exp = encrypt_bytes(dek, explanation.encode("utf-8")) if explanation else None

    report = Report(
        owner_id=current_user.id,
        report_date=report_date,
        report_type=report_type,
        hospital_name=hospital_name,
        doctor_name=doctor_name,
        language=language,
        encrypted_extracted_data=enc_data,
        encrypted_explanation=enc_exp,
    )
    db.add(report)
    db.flush()

    if file is not None:
        blob = await file.read()
        if blob:
            stored = StoredFile(
                owner_id=current_user.id,
                report_id=report.id,
                filename=file.filename or "report",
                content_type=file.content_type or "application/octet-stream",
                encrypted_blob=encrypt_bytes(dek, blob),
            )
            db.add(stored)

    db.commit()
    db.refresh(report)
    return {"id": report.id, "report_type": report.report_type, "created_at": report.created_at}


@router.get("")
def list_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    dek = _get_user_dek(current_user)
    rows = (
        db.query(Report)
        .filter(Report.owner_id == current_user.id)
        .order_by(Report.created_at.desc())
        .all()
    )
    results = []
    for r in rows:
        data = json.loads(decrypt_bytes(dek, r.encrypted_extracted_data).decode("utf-8"))
        results.append(
            {
                "id": r.id,
                "report_date": r.report_date.isoformat() if r.report_date else None,
                "report_type": r.report_type,
                "hospital_name": r.hospital_name,
                "doctor_name": r.doctor_name,
                "language": r.language,
                "extracted_data": data,
                "created_at": r.created_at.isoformat(),
            }
        )
    return results


@router.get("/{report_id}")
def get_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = db.get(Report, report_id)
    if not report or report.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Report not found.")
    dek = _get_user_dek(current_user)
    data = json.loads(decrypt_bytes(dek, report.encrypted_extracted_data).decode("utf-8"))
    exp = (
        json.loads(decrypt_bytes(dek, report.encrypted_explanation).decode("utf-8"))
        if report.encrypted_explanation
        else None
    )
    return {
        "id": report.id,
        "report_date": report.report_date.isoformat() if report.report_date else None,
        "report_type": report.report_type,
        "hospital_name": report.hospital_name,
        "doctor_name": report.doctor_name,
        "language": report.language,
        "extracted_data": data,
        "explanation": exp,
        "created_at": report.created_at.isoformat(),
    }


@router.get("/{report_id}/file")
def get_report_file(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = db.get(Report, report_id)
    if not report or report.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Report not found.")
    stored = db.query(StoredFile).filter(StoredFile.report_id == report_id).first()
    if not stored:
        raise HTTPException(status_code=404, detail="No file attached to this report.")
    dek = _get_user_dek(current_user)
    raw = decrypt_bytes(dek, stored.encrypted_blob)
    return Response(content=raw, media_type=stored.content_type)


class ReportUpdate(BaseModel):
    report_date: date | None = None
    report_type: str | None = None
    hospital_name: str | None = None
    doctor_name: str | None = None


@router.put("/{report_id}")
def update_report(
    report_id: int,
    body: ReportUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = db.get(Report, report_id)
    if not report or report.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Report not found.")
    if body.report_date is not None:
        report.report_date = body.report_date
    if body.report_type is not None:
        report.report_type = body.report_type
    if body.hospital_name is not None:
        report.hospital_name = body.hospital_name
    if body.doctor_name is not None:
        report.doctor_name = body.doctor_name
    db.commit()
    return {"status": "updated", "id": report.id}


@router.delete("/{report_id}")
def delete_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = db.get(Report, report_id)
    if not report or report.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Report not found.")
    db.delete(report)
    db.commit()
    return {"status": "deleted", "id": report_id}
