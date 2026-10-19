from app.modules.auth.application.use_cases.errors import UserNotFound
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.repositories import UserRepository
from app.shared.result import Err, Ok, Result


class GetUserUseCase:
    def __init__(self, users: UserRepository) -> None:
        self.users = users

    def execute(self, user_id: str) -> Result[User, UserNotFound]:
        user = self.users.get_user_by_id(user_id)
        if user is None:
            return Err(UserNotFound())
        return Ok(user)
