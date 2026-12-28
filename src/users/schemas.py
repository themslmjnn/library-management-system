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


class CreateUserPublic(CreateUserBase):
    password: str = Field(min_length=8, max_length=100)

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, password: str) -> str:
        return field_validators.validate_password(password)


class UserResponseBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    first_name: str
    last_name: str
    email: EmailStr
    phone_number: str


class UserResponseDetailed(UserResponseBase):
    username: str
    date_of_birth: date
    created_at: datetime
    role: UserRole
    is_active: bool
    created_by: int | None


class UserResponseMeDetailed(UserResponseBase):
    username: str
    date_of_birth: date | None
    created_at: datetime


class UpdateUserIdentityAdmin(BaseModel):
    first_name: str | None = Field(min_length=2, max_length=30, default=None)
    last_name: str | None = Field(min_length=2, max_length=30, default=None)
    date_of_birth: date | None = None

    @field_validator("first_name")
    @classmethod
    def _validate_first_name(cls, first_name: str | None) -> str | None:
        if first_name is None:
            return None

        return field_validators.validate_first_name(first_name)

    @field_validator("last_name")
    @classmethod
    def _validate_last_name(cls, last_name: str | None) -> str | None:
        if last_name is None:
            return None

        return field_validators.validate_first_name(last_name)


class UpdateProfileAdmin(BaseModel):
    first_name: str | None = Field(min_length=2, max_length=30, default=None)
    last_name: str | None = Field(min_length=2, max_length=30, default=None)
    date_of_birth: date | None = None


class UpdateUser(BaseModel):
    username: str | None = Field(min_length=6, max_length=20, default=None)
    first_name: str | None = Field(min_length=2, max_length=30, default=None)
    last_name: str | None = Field(min_length=2, max_length=30, default=None)
    date_of_birth: date | None = None
    email: EmailStr | None = None
    phone_number: str | None = Field(min_length=7, max_length=20, default=None)

    @field_validator("date_of_birth", mode="after")
    @classmethod
    def validate_date_of_birth(cls, field: date | None) -> date | None:
        if field is None:
            return None
        return field_validators.validate_date_of_birth(field)

    @field_validator("phone_number", mode="after")
    @classmethod
    def validate_phone_number(cls, field: str | None) -> str | None:
        if field is None:
            return None
        return field_validators.validate_phone_number(field)

    @field_validator("username")
    @classmethod
    def _validate_username(cls, v: str | None) -> str | None:
        if v is None:
            return None

        return field_validators.validate_username(v)

    @field_validator("first_name")
    @classmethod
    def _validate_first_name(cls, v: str | None) -> str | None:
        if v is None:
            return None

        return field_validators.validate_first_name(v)

    @field_validator("last_name")
    @classmethod
    def _validate_last_name(cls, v: str | None) -> str | None:
        return field_validators.validate_last_name(v)

    @field_validator("date_of_birth")
    @classmethod
    def _validate_date_of_birth(cls, v: date | None) -> date | None:
        if v is None:
            return None

        return field_validators.validate_date_of_birth(v)

    @field_validator("email")
    @classmethod
    def _validate_email(cls, v: str | None) -> str | None:
        return v.strip().lower()

    @field_validator("phone_number")
    @classmethod
    def _validate_phone_number(cls, v: str | None) -> str | None:
        return field_validators.validate_phone_number(v)


class UpdateMePassword(BaseModel):
    old_password: str
    new_password: str = Field(min_length=8)

    @field_validator("new_password")
    @classmethod
    def _validate_password_strength(cls, v: str) -> str:
        return field_validators.validate_password(v)


class UserFilters(BaseModel):
    username: str | None = Field(min_length=3, max_length=20, default=None)
    first_name: str | None = Field(min_length=3, max_length=30, default=None)
    last_name: str | None = Field(min_length=3, max_length=30, default=None)
    email: str | None = Field(min_length=3, max_length=20, default=None)
    phone_number: str | None = Field(min_length=3, max_length=20, default=None)
    role: UserRole | None = None
    is_active: bool | None = None


class EmailChangeRequest(BaseModel):
    new_email: EmailStr

    @field_validator("new_email")
    @classmethod
    def _validate_email(cls, v: str) -> str:
        return v.strip().lower()


class ConfirmEmailChange(BaseModel):
    code: str
