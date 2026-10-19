from typing import Never

from app.modules.auth.application.contracts import ListUsersResult
from app.modules.auth.domain.repositories import UserRepository
from app.shared.result import Ok, Result


class ListUsersUseCase:
    def __init__(self, users: UserRepository) -> None:
        self.users = users

    def execute(self, page: int, limit: int) -> Result[ListUsersResult, Never]:
        return Ok(
            ListUsersResult(
                users=self.users.get_users(page, limit),
                total=self.users.count_users(),
            )
        )
