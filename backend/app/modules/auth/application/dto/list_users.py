from dataclasses import dataclass

from app.modules.auth.domain.entities import User


@dataclass(frozen=True, slots=True)
class ListUsersResult:
    users: list[User]
    total: int
