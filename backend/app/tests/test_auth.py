from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, get_db
from app.main import app

SQLALCHEMY_TEST_URL = "sqlite:///./test_auth.db"
engine = create_engine(SQLALCHEMY_TEST_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(autouse=True)
def setup_test_db(monkeypatch):
    monkeypatch.setenv("MASTER_KEY", "test-master-key-for-auth-tests")
    monkeypatch.setenv("JWT_SECRET", "test-jwt-secret-for-auth-tests")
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


def test_register_login_me_logout():
    client = TestClient(app)
    res = client.post(
        "/auth/register",
        json={"email": "patient@example.com", "password": "strongpassword123"},
    )
    assert res.status_code == 201
    token = res.json()["access_token"]

    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "patient@example.com"
    assert me.json()["role"] == "patient"

    login = client.post(
        "/auth/login",
        json={"email": "patient@example.com", "password": "strongpassword123"},
    )
    assert login.status_code == 200
    assert "access_token" in login.json()

    logout = client.post("/auth/logout")
    assert logout.status_code == 200
