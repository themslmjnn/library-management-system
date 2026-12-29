import re
import string
from datetime import date

from pydantic_core import PydanticCustomError

_USERNAME_PATTERN = re.compile(r"^(?=.*[a-z])[a-z0-9_]+(?:\.[a-z0-9_]+)*$")


def validate_username(username: str) -> str:
    if not _USERNAME_PATTERN.fullmatch(username):
        raise PydanticCustomError(
            "invalid_username",
            "Username must contain lowercase English letters and numbers, "
            "may contain underscores, and dots cannot be consecutive or adjacent "
            "to underscores",
        )

    return username


_NAME_PATTERN = re.compile(r"^[A-Za-z]+$")


def validate_name(name: str, field_name: str) -> str:
    if not _NAME_PATTERN.fullmatch(name):
        raise PydanticCustomError(
            "invalid_name_characters",
            f"{field_name} can only contain English letters",
        )

    return name.capitalize()


def validate_first_name(first_name: str) -> str:
    return validate_name(first_name, "First name")


def validate_last_name(last_name: str) -> str:
    return validate_name(last_name, "Last name")


def validate_date_of_birth(birth_date: date) -> date:
    today = date.today()

    if birth_date >= today:
        raise PydanticCustomError(
            "date_of_birth_not_in_past",
            "Date of birth must be in the past",
        )

    age = (
        today.year
        - birth_date.year
        - ((today.month, today.day) < (birth_date.month, birth_date.day))
    )

    if age < 12:
        raise PydanticCustomError(
            "date_of_birth_too_young",
            "User must be at least 12 years old",
        )

    if age >= 90:
        raise PydanticCustomError(
            "date_of_birth_too_old",
            "User must be under 90 years old",
        )

    return birth_date


_PHONE_FORMAT_PATTERN = re.compile(r"\+[1-9][0-9]*(?: [0-9]+)*")


def validate_phone_number(phone_number: str) -> str:
    phone_number = phone_number.strip()
    digits = phone_number[1:].replace(" ", "")

    if not _PHONE_FORMAT_PATTERN.fullmatch(phone_number) or not (
        8 <= len(digits) <= 15
    ):
        raise PydanticCustomError(
            "invalid_phone_number",
            "Phone number must start with '+' followed by 8-15 "
            "digits. Single spaces are allowed between digits",
        )

    return "+" + digits


_ASCII_ALPHANUMERIC = frozenset(string.ascii_letters + string.digits)


def validate_password(password: str) -> str:
    if len(password) < 8:
        raise PydanticCustomError(
            "invalid_password_length",
            "Password must be at least 8 characters",
        )

    if len(password.encode()) > 72:
        raise PydanticCustomError(
            "invalid_password_length",
            f"Password must be at most {72} bytes. "
            "Non-English characters take more than one byte",
        )

    if not any(char in string.ascii_uppercase for char in password):
        raise PydanticCustomError(
            "password_no_uppercase",
            "Password must contain at least one uppercase English letter",
        )

    if not any(char in string.ascii_lowercase for char in password):
        raise PydanticCustomError(
            "password_no_lowercase",
            "Password must contain at least one lowercase English letter",
        )

    if not any(char in string.digits for char in password):
        raise PydanticCustomError(
            "password_no_digit",
            "Password must contain at least one digit (0-9)",
        )

    if not any(char not in _ASCII_ALPHANUMERIC for char in password):
        raise PydanticCustomError(
            "password_no_special_character",
            "Password must contain at least one special character "
            "(any character that is not an English letter or a digit)",
        )

    return password
