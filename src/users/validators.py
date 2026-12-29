import re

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
