import json
from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, get_db
from app.main import app

SQLALCHEMY_TEST_URL = "sqlite:///./test_shares.db"
engine = create_engine(SQLALCHEMY_TEST_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(autouse=True)
def setup_test_db(monkeypatch):
    monkeypatch.setenv("MASTER_KEY", "test-master-key-for-share-tests")
    monkeypatch.setenv("JWT_SECRET", "test-jwt-secret-for-share-tests-32b")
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


def test_share_pin_revoke_logs_and_account_delete():
    client = TestClient(app)
    reg = client.post(
        "/auth/register",
        json={"email": "owner@example.com", "password": "strongpassword123"},
    )
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    save = client.post(
        "/reports",
        headers=headers,
        data={"extracted_data": json.dumps([{"name": "TSH", "value": 2.1, "status": "normal"}])},
    )
    report_id = save.json()["id"]

    share = client.post(
        "/shares",
        headers=headers,
        json={"report_ids": [report_id], "expires_in_hours": 24, "pin": "4321"},
    )
    assert share.status_code == 200
    share_id = share.json()["id"]
    share_token = share.json()["token"]

    # Wrong PIN fails
    assert client.get(f"/shares/{share_token}?pin=0000").status_code == 401
    # Correct PIN succeeds and logs access
    ok = client.get(f"/shares/{share_token}?pin=4321")
    assert ok.status_code == 200
    assert len(ok.json()["reports"]) == 1

    logs = client.get(f"/shares/{share_id}/logs", headers=headers)
    assert logs.status_code == 200
    assert len(logs.json()) == 1

    # Revoke
    assert client.post(f"/shares/{share_id}/revoke", headers=headers).status_code == 200
    assert client.get(f"/shares/{share_token}?pin=4321").status_code == 404

    # Hard delete account
    assert client.delete("/account", headers=headers).status_code == 200
    assert client.get("/auth/me", headers=headers).status_code == 401
