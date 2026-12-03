import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.database import SessionLocal
from app.models.user import User
from app.services.auth_service import hash_password
from app.services.encryption import generate_user_dek, wrap_dek


def main() -> None:
    email = os.getenv("ADMIN_EMAIL", "").strip().lower()
    password = os.getenv("ADMIN_PASSWORD", "")
    if not email or not password:
        raise SystemExit("Set ADMIN_EMAIL and ADMIN_PASSWORD in environment before running.")

    db = SessionLocal()
    try:
        if db.query(User).filter(User.email == email).first():
            print(f"Admin {email} already exists.")
            return
        admin = User(
            email=email,
            password_hash=hash_password(password),
            role="admin",
            wrapped_dek=wrap_dek(generate_user_dek()),
        )
        db.add(admin)
        db.commit()
        print(f"Created admin user: {email}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
