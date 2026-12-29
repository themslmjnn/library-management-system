import re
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

    return name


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
