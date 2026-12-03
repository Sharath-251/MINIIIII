import json
from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, get_db
from app.main import app

SQLALCHEMY_TEST_URL = "sqlite:///./test_reports.db"
engine = create_engine(SQLALCHEMY_TEST_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(autouse=True)
def setup_test_db(monkeypatch):
    monkeypatch.setenv("MASTER_KEY", "test-master-key-for-report-tests")
    monkeypatch.setenv("JWT_SECRET", "test-jwt-secret-for-report-tests-32b")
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


def _register_and_token(client: TestClient, email: str) -> str:
    res = client.post(
        "/auth/register",
        json={"email": email, "password": "strongpassword123"},
    )
    return res.json()["access_token"]


def test_report_ownership_and_delete():
    client = TestClient(app)
    token_a = _register_and_token(client, "usera@example.com")
    token_b = _register_and_token(client, "userb@example.com")

    save = client.post(
        "/reports",
        headers={"Authorization": f"Bearer {token_a}"},
        data={
            "extracted_data": json.dumps([{"name": "Hemoglobin", "value": 13.5, "status": "normal"}]),
            "report_type": "CBC",
        },
    )
    assert save.status_code == 201
    report_id = save.json()["id"]

    # User B cannot see User A's report
    res_b = client.get(
        f"/reports/{report_id}",
        headers={"Authorization": f"Bearer {token_b}"},
    )
    assert res_b.status_code == 404

    # User A can see and delete it
    res_a = client.get(
        f"/reports/{report_id}",
        headers={"Authorization": f"Bearer {token_a}"},
    )
    assert res_a.status_code == 200

    del_a = client.delete(
        f"/reports/{report_id}",
        headers={"Authorization": f"Bearer {token_a}"},
    )
    assert del_a.status_code == 200
    assert (
        client.get(
            f"/reports/{report_id}",
            headers={"Authorization": f"Bearer {token_a}"},
        ).status_code
        == 404
    )
