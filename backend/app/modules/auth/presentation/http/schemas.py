from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr, field_validator

from app.modules.auth.domain.enums import Role, UserStatus


class LoginBody(BaseModel):
    email: EmailStr = Field(max_length=254)
    password: SecretStr = Field(min_length=1, max_length=1024)


class ChangePasswordBody(BaseModel):
    current_password: SecretStr = Field(min_length=1, max_length=1024)
    new_password: SecretStr = Field(min_length=12, max_length=1024)


class CreateUserBody(BaseModel):
    email: EmailStr = Field(max_length=254)
    password: SecretStr = Field(min_length=12, max_length=255)
    full_name: str = Field(min_length=1, max_length=150)
    role: Role

    @field_validator("role")
    @classmethod
    def _reject_admin_registration(cls, role: Role) -> Role:
        if role is Role.ADMIN:
            raise ValueError("Admin accounts cannot be created through this endpoint")
        return role


class LoginResponse(BaseModel):
    expires_in: int


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    role: Role
    email: str
    full_name: str
    status: UserStatus
    created_at: datetime
    updated_at: datetime
