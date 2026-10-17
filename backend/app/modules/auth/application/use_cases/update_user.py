from app.modules.auth.application.dto import UpdateUserRequest
from app.modules.auth.application.errors import (
    EmailAlreadyExists,
    SelfUpdateForbidden,
    UserNotFound,
)
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.repositories import UserRepository
from app.shared.result import Err, Ok, Result


class UpdateUserUseCase:
    def __init__(self, users: UserRepository) -> None:
        self.users = users

    def execute(
        self, actor: User, request: UpdateUserRequest
    ) -> Result[User, UserNotFound | SelfUpdateForbidden | EmailAlreadyExists]:
        if request.user_id == actor.id and (
            request.role is not None or request.status is not None
        ):
            return Err(SelfUpdateForbidden())

        user = self.users.get_user_by_id(request.user_id)
        if user is None:
            return Err(UserNotFound())

        if (
            request.email is not None
            and request.email.lower() != user.email.lower()
            and self.users.get_user_by_email(request.email) is not None
        ):
            return Err(EmailAlreadyExists())

        if request.full_name is not None:
            user.full_name = request.full_name
        if request.email is not None:
            user.email = request.email
        if request.role is not None:
            user.role = request.role
        if request.status is not None:
            user.status = request.status

        return Ok(self.users.update_user(user))
