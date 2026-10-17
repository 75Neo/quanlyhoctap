from dataclasses import dataclass

from app.modules.auth.domain.enums import Role, UserStatus


@dataclass(frozen=True, slots=True)
class UpdateUserRequest:
    user_id: str
    full_name: str | None = None
    email: str | None = None
    role: Role | None = None
    status: UserStatus | None = None
