from datetime import date, datetime, timezone
from sqlalchemy import Date, DateTime, ForeignKey, LargeBinary, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    report_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    report_type: Mapped[str] = mapped_column(String(100), default="Lab Report", nullable=False)
    hospital_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    doctor_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    language: Mapped[str] = mapped_column(String(32), default="English", nullable=False)
    encrypted_extracted_data: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    encrypted_explanation: Mapped[bytes | None] = mapped_column(LargeBinary, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    owner = relationship("User", back_populates="reports")
    files = relationship("StoredFile", back_populates="report", cascade="all, delete-orphan")
    chat_messages = relationship("ChatMessage", back_populates="report", cascade="all, delete-orphan")
