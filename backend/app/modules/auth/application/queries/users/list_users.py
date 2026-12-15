from dataclasses import dataclass

from app.modules.auth.domain.entities import User
from app.modules.auth.domain.repositories.user_repository import UserListRepository
from app.modules.auth.domain.types import Role, UserStatus
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListUsers:
    page: int
    limit: int
    search: str | None = None
    status: UserStatus | None = None
    role: Role | None = None


class ListUsersHandler:
    def __init__(self, users: UserListRepository) -> None:
        self.users = users

    def handle(self, query: ListUsers) -> Page[User]:
        return Page(
            items=self.users.get_users(
                query.page,
                query.limit,
                search=query.search,
                status=query.status,
                role=query.role,
            ),
            total=self.users.count_users(
                search=query.search, status=query.status, role=query.role
            ),
        )
