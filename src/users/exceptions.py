from fastapi import status

from src.core.exceptions.exceptions import AppException


# HTTP404
class UserNotFoundError(AppException):
    status_code = status.HTTP_404_NOT_FOUND
    detail = "User not found"
    error_code = "USER_NOT_FOUND"


# HTTP409
class UsernameAlreadyTakenError(AppException):
    status_code = status.HTTP_409_CONFLICT
    detail = "Username is already taken"
    error_code = "USERNAME_ALREADY_TAKEN"


class PhoneNumberAlreadyTakenError(AppException):
    status_code = status.HTTP_409_CONFLICT
    detail = "Phone number is already taken"
    error_code = "PHONE_NUMBER_ALREADY_TAKEN"


class EmailAlreadyTakenError(AppException):
    status_code = status.HTTP_409_CONFLICT
    detail = "Email is already taken"
    error_code = "EMAIL_ALREADY_TAKEN"


class UserAlreadyInactiveError(AppException):
    status_code = status.HTTP_409_CONFLICT
    detail = "User is already inactive"
    error_code = "USER_ALREADY_INACTIVE"


class UserAlreadyActiveError(AppException):
    status_code = status.HTTP_409_CONFLICT
    detail = "User is already active"
    error_code = "USER_ALREADY_ACTIVE"


# HANDLERS
def handle_username_integrity_error(constraint_name: str | None) -> None:
    if constraint_name == "users_username_key":
        raise UsernameAlreadyTakenError()


def handle_phone_number_integrity_error(constraint_name: str | None) -> None:
    if constraint_name == "users_phone_number_key":
        raise PhoneNumberAlreadyTakenError()


def handle_email_integrity_error(constraint_name: str | None) -> None:
    if constraint_name == "users_email_key":
        raise EmailAlreadyTakenError()
