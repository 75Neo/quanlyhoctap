from dataclasses import dataclass, field

from app.modules.auth.domain.enums import Role


@dataclass(frozen=True, slots=True)
class CreateUserRequest:
    email: str
    password: str = field(repr=False)
    full_name: str
    role: Role
