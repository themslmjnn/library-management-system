from datetime import date

from pydantic_core import PydanticCustomError


def validate_username(username: str) -> str:
    if any(symbol in "\\~`!@#$%^&*()-=+{}[]|;:'<>,/?\"" for symbol in username):
        raise PydanticCustomError(
            "invalid_username_symbols",
            "Username can only contain (.) and (_) symbols",
        )

    if not username.replace(".", "").replace("_", "").isalnum():
        raise PydanticCustomError(
            "invalid_username_characters",
            "Username can only contain lowercase letters and numbers",
        )

    return username


def validate_first_name(first_name: str) -> str:
    if not first_name.isalpha():
        raise PydanticCustomError(
            "invalid_first_name_characters",
            "First name can only contain letters",
        )

    return first_name


def validate_last_name(last_name: str) -> str:
    if not last_name.isalpha():
        raise PydanticCustomError(
            "invalid_first_name_characters",
            "Last name can only contain letters",
        )

    return last_name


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
    if age > 90:
        raise PydanticCustomError(
            "date_of_birth_too_old",
            "User must be under 90 years old",
        )

    return birth_date


def validate_phone_number(phone_number: str) -> str:
    phone_number = phone_number.strip()

    if not phone_number.startswith("+"):
        raise PydanticCustomError(
            "phone_number_invalid_format",
            "Phone number must start with '+'",
        )

    if not all(char.isdigit() or char == " " for char in phone_number[1:]):
        raise PydanticCustomError(
            "phone_number_invalid_format",
            "Phone number may contain only digits and spaces after '+'",
        )

    digit_count = sum(char.isdigit() for char in phone_number)

    if not 7 <= digit_count <= 15:
        raise PydanticCustomError(
            "phone_number_invalid_length",
            "Phone number must contain between 7 and 15 digits",
        )

    return phone_number


def validate_password(password: str) -> str:
    if not any(c.isupper() for c in password):
        raise PydanticCustomError(
            "password_no_uppercase",
            "Password must contain at least one uppercase letter",
        )

    if not any(c.isdigit() for c in password):
        raise PydanticCustomError(
            "password_no_digit",
            "Password must contain at least one digit",
        )

    if not any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
        raise PydanticCustomError(
            "password_no_special_character",
            "Password must contain at least one special character",
        )

    return password
