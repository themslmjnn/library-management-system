import re

from pydantic_core import PydanticCustomError

USERNAME_PATTERN = re.compile(r"^(?=.*[a-z])[a-z0-9_]+(?:\.[a-z0-9_]+)*$")


def validate_username(username: str) -> str:
    if not USERNAME_PATTERN.fullmatch(username):
        raise PydanticCustomError(
            "invalid_username",
            "Username must contain lowercase English letters and numbers, "
            "may contain underscores, and dots cannot be consecutive or adjacent "
            "to underscores",
        )

    return username
