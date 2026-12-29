from enum import StrEnum


class EmailStatus(StrEnum):
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"


class EmailSortField(StrEnum):
    CREATED_AT = "created_at"
    EMAIL_TYPE = "email_type"
    STATUS = "status"


class EmailType(StrEnum):
    ACCOUNT_ACTIVATION = "account_activation"
    ACCOUNT_CREATED = "account_created"
