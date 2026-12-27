from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from src.utils import validators as field_validators
from src.utils.enums import UserRole


class CreateUserBase(BaseModel):
    username: str = Field(min_length=6, max_length=20)
    first_name: str = Field(min_length=3, max_length=30)
    last_name: str = Field(min_length=3, max_length=30)
    date_of_birth: date | None
    email: EmailStr
    phone_number: str

    @field_validator("username")
    @classmethod
    def _validate_username(cls, username: str) -> str:
        return field_validators.validate_username(username)

    @field_validator("first_name")
    @classmethod
    def _validate_first_name(cls, first_name: str) -> str:
        return field_validators.validate_first_name(first_name)

    @field_validator("last_name")
    @classmethod
    def _validate_last_name(cls, last_name: str) -> str:
        return field_validators.validate_last_name(last_name)

    @field_validator("date_of_birth")
    @classmethod
    def _validate_date_of_birth(cls, date_of_birth: date | None) -> date | None:
        if date_of_birth is None:
            return None

        return field_validators.validate_date_of_birth(date_of_birth)

    @field_validator("email")
    @classmethod
    def _normalise_email(cls, email: str) -> str:
        return email.strip().lower()

    @field_validator("phone_number")
    @classmethod
    def _validate_phone_number(cls, phone_number: str) -> str:
        return field_validators.validate_phone_number(phone_number)


class CreateUserAdmin(CreateUserBase):
    role: Literal[
        UserRole.library_admin, UserRole.receptionist, UserRole.member, UserRole.guest
    ]


class UserResponseBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    first_name: str
    last_name: str
    email: EmailStr
    phone_number: str


class UserResponseAdminDetailed(UserResponseBase):
    username: str
    date_of_birth: date | None
    role: UserRole
    is_active: bool
    created_by: int | None
    created_at: datetime
