from datetime import UTC, datetime, timedelta

from src.emails.enums import EmailStatus
from src.emails.models import Email

RETRY_DELAY = timedelta(minutes=2)


def mark_failed_attempt(record: Email, error: str) -> None:
    record.retry_count += 1
    record.last_error = error[:500]

    if record.retry_count >= record.max_retries:
        record.status = EmailStatus.FAILED
    else:
        record.scheduled_for = datetime.now(UTC) + RETRY_DELAY * record.retry_count


def mark_sent(record: Email) -> None:
    record.status = EmailStatus.SENT
    record.sent_at = datetime.now(UTC)
