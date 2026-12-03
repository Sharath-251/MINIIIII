from datetime import datetime, timedelta, timezone
import hashlib
import json
import secrets
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.access_log import AccessLog
from app.models.report import Report
from app.models.share_link import ShareLink
from app.models.user import User
from app.services.auth_service import get_current_user, hash_password, verify_password
from app.services.encryption import decrypt_bytes, unwrap_dek

router = APIRouter(prefix="/shares", tags=["shares"])


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


class CreateShareRequest(BaseModel):
    report_ids: list[int]
    expires_in_hours: int = 24
    pin: str | None = None


@router.post("")
def create_share_link(
    body: CreateShareRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not body.report_ids:
        raise HTTPException(status_code=400, detail="Select at least one report to share.")

    owned_count = (
        db.query(Report)
        .filter(Report.owner_id == current_user.id, Report.id.in_(body.report_ids))
        .count()
    )
    if owned_count != len(set(body.report_ids)):
        raise HTTPException(status_code=403, detail="One or more reports do not belong to you.")

    raw_token = secrets.token_urlsafe(24)
    link = ShareLink(
        owner_id=current_user.id,
        token_hash=_hash_token(raw_token),
        pin_hash=hash_password(body.pin) if body.pin else None,
        scope_report_ids=json.dumps(list(set(body.report_ids))),
        expires_at=datetime.now(timezone.utc) + timedelta(hours=body.expires_in_hours),
        revoked=False,
    )
    db.add(link)
    db.commit()
    db.refresh(link)
    return {"id": link.id, "token": raw_token, "expires_at": link.expires_at.isoformat()}


@router.get("/{token}")
def view_shared_reports(
    token: str,
    request: Request,
    pin: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    link = db.query(ShareLink).filter(ShareLink.token_hash == _hash_token(token)).first()
    if not link or link.revoked:
        raise HTTPException(status_code=404, detail="Share link is invalid or revoked.")

    now = datetime.now(timezone.utc)
    expires_at = link.expires_at if link.expires_at.tzinfo else link.expires_at.replace(tzinfo=timezone.utc)
    if expires_at < now:
        raise HTTPException(status_code=410, detail="Share link has expired.")

    if link.pin_hash:
        if not pin or not verify_password(pin, link.pin_hash):
            raise HTTPException(status_code=401, detail="Valid PIN required.")

    log = AccessLog(
        share_link_id=link.id,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent", "")[:255],
    )
    db.add(log)
    db.commit()

    owner = db.get(User, link.owner_id)
    dek = unwrap_dek(owner.wrapped_dek)
    report_ids = json.loads(link.scope_report_ids)
    reports = (
        db.query(Report)
        .filter(Report.owner_id == owner.id, Report.id.in_(report_ids))
        .all()
    )
    return {
        "reports": [
            {
                "id": r.id,
                "report_date": r.report_date.isoformat() if r.report_date else None,
                "report_type": r.report_type,
                "extracted_data": json.loads(decrypt_bytes(dek, r.encrypted_extracted_data).decode("utf-8")),
            }
            for r in reports
        ]
    }


@router.post("/{share_id}/revoke")
def revoke_share_link(
    share_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    link = db.get(ShareLink, share_id)
    if not link or link.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Share link not found.")
    link.revoked = True
    db.commit()
    return {"status": "revoked", "id": share_id}


@router.get("/{share_id}/logs")
def get_share_logs(
    share_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    link = db.get(ShareLink, share_id)
    if not link or link.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Share link not found.")
    logs = db.query(AccessLog).filter(AccessLog.share_link_id == share_id).all()
    return [
        {
            "id": log.id,
            "accessed_at": log.accessed_at.isoformat(),
            "ip_address": log.ip_address,
        }
        for log in logs
    ]
