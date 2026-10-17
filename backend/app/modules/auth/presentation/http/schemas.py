from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    SecretStr,
    field_validator,
    model_validator,
)

from app.modules.auth.domain.enums import Role, UserStatus


class LoginBody(BaseModel):
    email: EmailStr = Field(max_length=254)
    password: SecretStr = Field(min_length=1, max_length=1024)


class ChangePasswordBody(BaseModel):
    current_password: SecretStr = Field(min_length=1, max_length=1024)
    new_password: SecretStr = Field(min_length=12, max_length=1024)


class ResetUserPasswordBody(BaseModel):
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


class UpdateUserBody(BaseModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=150)
    email: EmailStr | None = Field(default=None, max_length=254)
    role: Role | None = None
    status: UserStatus | None = None

    @field_validator("role")
    @classmethod
    def _reject_admin_role(cls, role: Role | None) -> Role | None:
        if role is Role.ADMIN:
            raise ValueError("Admin accounts cannot be assigned through this endpoint")
        return role

    @model_validator(mode="after")
    def _require_a_field(self) -> "UpdateUserBody":
        if all(
            value is None
            for value in (self.full_name, self.email, self.role, self.status)
        ):
            raise ValueError("At least one field must be provided")
        return self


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


class UserListResponse(BaseModel):
    items: list[UserResponse]
    page: int
    limit: int
    total: int
