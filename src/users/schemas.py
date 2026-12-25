from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, field_validator

from src.users.models import UserRole
from src.utils import validators as field_validators
from src.utils.base_schema import BaseSchema


class CreateUserBase(BaseModel):
    username: str = Field(min_length=6, max_length=20)
    first_name: str = Field(min_length=3, max_length=30)
    last_name: str = Field(min_length=3, max_length=30)
    date_of_birth: date | None
    email: EmailStr
    phone_number: str

    @field_validator("username")
    @classmethod
    def _validate_username(cls, v: str) -> str:
        return field_validators.validate_username(v)

    @field_validator("first_name")
    @classmethod
    def _validate_first_name(cls, v: str) -> str:
        return field_validators.validate_first_name(v)

    @field_validator("last_name")
    @classmethod
    def _validate_last_name(cls, v: str) -> str:
        return field_validators.validate_last_name(v)

    @field_validator("date_of_birth")
    @classmethod
    def _validate_date_of_birth(cls, v: date | None) -> date | None:
        if v is None:
            return None

        return field_validators.validate_date_of_birth(v)

    @field_validator("email")
    @classmethod
    def _validate_email(cls, v: str) -> str:
        return v.strip().lower()

    @field_validator("phone_number")
    @classmethod
    def _validate_phone_number(cls, v: str) -> str:
        return field_validators.validate_phone_number(v)


class CreateUserAdmin(CreateUserBase):
    role: Literal[
        UserRole.library_admin, UserRole.receptionist, UserRole.member, UserRole.guest
    ]


class CreateUserPublic(CreateUserBase):
    password: str

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        return field_validators.validate_password(v)


class UserResponseBase(BaseSchema):
    id: int
    first_name: str
    last_name: str
    email: EmailStr
    phone_number: str


class UserResponseAdminDetailed(UserResponseBase):
    username: str
    date_of_birth: date | None
    created_at: datetime
    role: UserRole
    is_active: bool
    created_by: int | None = None


class UserResponseStaffDetailed(UserResponseBase):
    role: UserRole
    is_active: bool


class UserResponseMeDetailed(UserResponseBase):
    username: str
    date_of_birth: date | None
    created_at: datetime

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


class SearchUserBase(BaseModel):
    first_name: str | None = Field(min_length=3, max_length=30, default=None)
    last_name: str | None = Field(min_length=3, max_length=30, default=None)
    email: str | None = Field(min_length=3, max_length=20, default=None)


class SearchUserAdmin(SearchUserBase):
    username: str | None = Field(min_length=3, max_length=20, default=None)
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
