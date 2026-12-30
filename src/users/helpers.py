from src.users import exceptions as user_exceptions
from src.users.enums import UserRole

MANAGEABLE_ROLES: dict[UserRole, frozenset[UserRole]] = {
    UserRole.library_admin: frozenset(
        {UserRole.receptionist, UserRole.member, UserRole.guest}
    ),
    UserRole.receptionist: frozenset({UserRole.member, UserRole.guest}),
}


def get_manageable_roles(actor_role: UserRole) -> frozenset[UserRole]:
    return MANAGEABLE_ROLES[actor_role]


def raise_for_unique_violation(constraint_name: str | None) -> None:
    user_exceptions.handle_username_integrity_error(constraint_name)
    user_exceptions.handle_phone_number_integrity_error(constraint_name)
    user_exceptions.handle_email_integrity_error(constraint_name)
