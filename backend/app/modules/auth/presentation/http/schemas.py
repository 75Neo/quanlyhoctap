from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr

from app.modules.auth.domain.enums import Role, UserStatus


class LoginBody(BaseModel):
    email: EmailStr = Field(max_length=254)
    password: SecretStr = Field(min_length=1, max_length=1024)


class ChangePasswordBody(BaseModel):
    current_password: SecretStr = Field(min_length=1, max_length=1024)
    new_password: SecretStr = Field(min_length=12, max_length=1024)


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
