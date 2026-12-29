from enum import StrEnum


class UserRole(StrEnum):
    system_admin = "system_admin"
    library_admin = "library_admin"
    receptionist = "receptionist"
    member = "member"
    guest = "guest"


class UserSortField(StrEnum):
    created_at = "created_at"
    first_name = "first_name"
    last_name = "last_name"
