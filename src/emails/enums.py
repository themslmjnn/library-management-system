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
    ADMIN_IDENTITY_OVERRIDE = "admin_identity_override"
    ADMIN_CREDENTIALS_OVERRIDE = "admin_credentials_override"
    ADMIN_ACCOUNT_DEACTIVATED = "admin_account_deactivated"
    ADMIN_ACCOUNT_REACTIVATED = "admin_account_reactivated"
