from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, get_db
from app.main import app
from app.models.user import User
from app.services.auth_service import create_access_token, hash_password

SQLALCHEMY_TEST_URL = "sqlite:///./test_roles.db"
engine = create_engine(SQLALCHEMY_TEST_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(autouse=True)
def setup_test_db(monkeypatch):
    monkeypatch.setenv("MASTER_KEY", "test-master-key-for-role-tests")
    monkeypatch.setenv("JWT_SECRET", "test-jwt-secret-for-role-tests-32b")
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


def test_doctor_registration_and_admin_approval():
    client = TestClient(app)
    doc = client.post(
        "/doctors/register",
        json={
            "email": "dr.rao@example.com",
            "password": "strongpassword123",
            "registration_number": "MCI-99881",
            "specialization": "Cardiology",
            "hospital": "City General",
        },
    )
    assert doc.status_code == 201
    doc_id = doc.json()["user"]["id"]
    doc_token = doc.json()["access_token"]

    # Create admin directly in test DB
    db = TestingSessionLocal()
    admin = User(
        email="admin@example.com",
        password_hash=hash_password("adminpassword123"),
        role="admin",
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    admin_token = create_access_token(admin.id, "admin")
    db.close()

    # Patient/doctor cannot access admin endpoint
    assert (
        client.get("/admin/doctors/pending", headers={"Authorization": f"Bearer {doc_token}"}).status_code
        == 403
    )

    pending = client.get(
        "/admin/doctors/pending", headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert pending.status_code == 200
    assert len(pending.json()) == 1

    approve = client.post(
        f"/admin/doctors/{doc_id}/approve",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert approve.status_code == 200
    assert approve.json()["status"] == "approved"
