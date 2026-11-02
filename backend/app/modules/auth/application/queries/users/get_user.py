from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.auth.application.errors import UserNotFound
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.repositories import UserRepository


@dataclass(frozen=True, slots=True)
class GetUser:
    user_id: str


class GetUserHandler:
    def __init__(self, users: UserRepository) -> None:
        self.users = users

    def handle(self, query: GetUser) -> Result[User, UserNotFound]:
        user = self.users.get_user_by_id(query.user_id)
        if user is None:
            return Failure(UserNotFound())
        return Success(user)
