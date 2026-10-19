from collections.abc import Callable

from app.modules.auth.application.contracts import UpdateUserRequest
from app.modules.auth.application.use_cases.errors import (
    EmailAlreadyExists,
    ProfileRoleConflict,
    SelfUpdateForbidden,
    UserNotFound,
)
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.repositories import UserRepository
from app.modules.auth.domain.types import Role
from app.shared.result import Err, Ok, Result


class UpdateUserUseCase:
    def __init__(
        self,
        users: UserRepository,
        can_change_role: Callable[[str, Role], bool],
    ) -> None:
        self.users = users
        self.can_change_role = can_change_role

    def execute(
        self, actor: User, request: UpdateUserRequest
    ) -> Result[
        User,
        UserNotFound | SelfUpdateForbidden | EmailAlreadyExists | ProfileRoleConflict,
    ]:
        if request.user_id == actor.id and (
            request.role is not None or request.status is not None
        ):
            return Err(SelfUpdateForbidden())

        user = self.users.get_user_by_id(request.user_id)
        if user is None:
            return Err(UserNotFound())
        if (
            request.role is not None
            and request.role != user.role
            and not self.can_change_role(user.id, request.role)
        ):
            return Err(ProfileRoleConflict())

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
