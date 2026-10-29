from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database.connection import Base
from src.emails.enums import EmailSendingStatus, EmailType


class Email(Base):
    __tablename__ = "emails"

    recipient: Mapped[str] = mapped_column(String(100), nullable=False)
    subject: Mapped[str] = mapped_column(String(200), nullable=False)
    html_body: Mapped[str] = mapped_column(Text, nullable=False)
    email_type: Mapped[EmailType] = mapped_column(Enum(EmailType), nullable=False)
    status: Mapped[str] = mapped_column(
        Enum(EmailSendingStatus),
        nullable=False,
        default=EmailSendingStatus.pending,
        index=True,
    )
    retry_count: Mapped[int] = mapped_column(nullable=False, default=0)
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    sent_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    triggered_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    triggered_by_user: Mapped["User | None"] = relationship(
        "User", foreign_keys=[triggered_by]
    )  # noqa: F821
