from datetime import datetime, timedelta, timezone
import json
from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, get_db
from app.main import app
from app.models.access_grant import AccessGrant
from app.models.doctor_profile import DoctorProfile
from app.services.access_service import has_access

SQLALCHEMY_TEST_URL = "sqlite:///./test_access.db"
engine = create_engine(SQLALCHEMY_TEST_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(autouse=True)
def setup_test_db(monkeypatch):
    monkeypatch.setenv("MASTER_KEY", "test-master-key-for-access-tests")
    monkeypatch.setenv("JWT_SECRET", "test-jwt-secret-for-access-tests-32b")
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    yield
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


def test_access_grant_lifecycle_and_denials():
    client = TestClient(app)
    p = client.post(
        "/auth/register",
        json={"email": "pat@example.com", "password": "strongpassword123"},
    )
    p_token = p.json()["access_token"]
    p_headers = {"Authorization": f"Bearer {p_token}"}

    rep = client.post(
        "/reports",
        headers=p_headers,
        data={"extracted_data": json.dumps([{"name": "Hb", "value": 13.0}])},
    )
    report_id = rep.json()["id"]

    doc = client.post(
        "/doctors/register",
        json={
            "email": "doc@example.com",
            "password": "strongpassword123",
            "registration_number": "MCI-123",
            "specialization": "General",
            "hospital": "Metro",
        },
    )
    doc_id = doc.json()["user"]["id"]

    # Unapproved doctor cannot be granted access
    bad = client.post(
        "/access/grants",
        headers=p_headers,
        json={"doctor_id": doc_id, "report_ids": [report_id], "expires_in_hours": 24},
    )
    assert bad.status_code == 400

    # Approve doctor in DB
    db = TestingSessionLocal()
    prof = db.query(DoctorProfile).filter(DoctorProfile.user_id == doc_id).first()
    prof.verification_status = "approved"
    db.commit()

    # Grant access
    ok = client.post(
        "/access/grants",
        headers=p_headers,
        json={"doctor_id": doc_id, "report_ids": [report_id], "expires_in_hours": 24},
    )
    assert ok.status_code == 200
    grant_id = ok.json()["grant_ids"][0]
    assert has_access(db, doc_id, report_id) is True
    assert has_access(db, doc_id, report_id + 999) is False
    assert has_access(db, doc_id + 999, report_id) is False

    # Revoke
    assert client.delete(f"/access/grants/{grant_id}", headers=p_headers).status_code == 200
    db.expire_all()
    assert has_access(db, doc_id, report_id) is False

    # Expired grant
    expired = AccessGrant(
        patient_id=p.json()["user"]["id"],
        doctor_id=doc_id,
        report_id=report_id,
        expires_at=datetime.now(timezone.utc) - timedelta(hours=1),
        revoked=False,
    )
    db.add(expired)
    db.commit()
    assert has_access(db, doc_id, report_id) is False
    db.close()
