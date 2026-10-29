from enum import StrEnum


class UserRole(StrEnum):
    system_admin = "system_admin"
    library_admin = "library_admin"
    receptionist = "receptionist"
    member = "member"
    guest = "guest"


class BookCategory(StrEnum):
    self_improvement = "self improvement"
    fiction = "fiction"
    stories = "stories"
    history = "history"
    science = "science"
    others = "others"


class EmailType(StrEnum):
    invite = "invite"
    password_reset_admin = "password_reset_admin"
    activation_with_token = "activation_with_token"
    activation_with_code = "activation_with_code"
    account_deactivation = "account_deactivation"
    account_activation = "account_activation"
    admin_email_override = "admin_email_override"


class EmailSendingStatus(StrEnum):
    pending = "pending"
    sent = "sent"
    failed = "failed"


class UserSortField(StrEnum):
    created_at = "created_at"
    first_name = "first_name"
    last_name = "last_name"


class BookSortField(StrEnum):
    created_at = "created_at"
    title = "title"
    author = "author"


class OrderBy(StrEnum):
    asc = "asc"
    desc = "desc"
