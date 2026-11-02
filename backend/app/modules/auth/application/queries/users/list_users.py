from dataclasses import dataclass

from app.modules.auth.domain.entities import User
from app.modules.auth.domain.repositories import UserRepository
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListUsers:
    page: int
    limit: int


class ListUsersHandler:
    def __init__(self, users: UserRepository) -> None:
        self.users = users

    def handle(self, query: ListUsers) -> Page[User]:
        return Page(
            items=self.users.get_users(query.page, query.limit),
            total=self.users.count_users(),
        )
