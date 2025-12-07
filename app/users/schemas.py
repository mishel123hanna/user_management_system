from datetime import datetime
from enum import Enum

from pydantic import BaseModel, EmailStr, Field, FieldValidationInfo, field_validator


class UserRole(str, Enum):
    user = "user"
    admin = "admin"


class UserCreate(BaseModel):
    email: EmailStr
    name: str
    password: str
    confirm_password: str

    @field_validator("password")
    def validate_password(cls, password_value: str) -> str:
        if len(password_value) < 8:
            raise ValueError("Password must be 8 characters at least")
        if not any(v.isupper() for v in password_value):
            raise ValueError("Password must contain one upper letter at least")
        if not any(v.isdigit() for v in password_value):
            raise ValueError("Password must contain one number at least")
        return password_value

    @field_validator("confirm_password")
    def matches_password(cls, conf_pass_value: str, info: FieldValidationInfo) -> str:
        password_value = info.data.get("password") if info.data else None
        if password_value and conf_pass_value != password_value:
            raise ValueError("confirm password and password did not match")
        return conf_pass_value


class UserData(BaseModel):
    id: int | None = Field()
    email: EmailStr = Field()
    name: str = Field()
    role: UserRole = Field()
    is_active: bool = Field()
    created_at: datetime = Field()


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    email: EmailStr | None = None
    role: UserRole | None = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    name: str | None = None
    password: str | None = None
    confirm_password: str | None = None

    @field_validator("password")
    def validate_password(cls, password_value: str | None) -> str | None:
        if password_value is None:
            return password_value
        if len(password_value) < 8:
            raise ValueError("Password must be 8 characters at least")
        if not any(v.isupper() for v in password_value):
            raise ValueError("Password must contain one upper letter at least")
        if not any(v.isdigit() for v in password_value):
            raise ValueError("Password must contain one number at least")
        return password_value

    @field_validator("confirm_password")
    def matches_password(cls, conf_pass_value: str | None, info: FieldValidationInfo):
        password_value = info.data.get("password") if info.data else None
        if password_value:
            if conf_pass_value is None:
                raise ValueError("confirm_password is required when updating password")
            if conf_pass_value != password_value:
                raise ValueError("confirm password and password did not match")
        return conf_pass_value


class AdminUserUpdate(BaseModel):
    role: UserRole | None = None
    is_active: bool | None = None
