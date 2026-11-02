from collections.abc import Callable
from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.auth.application.errors import (
    EmailAlreadyExists,
    ProfileRoleConflict,
    SelfUpdateForbidden,
    UserNotFound,
)
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.repositories import UserRepository
from app.modules.auth.domain.types import Role, UserStatus


@dataclass(frozen=True, slots=True)
class UpdateUser:
    actor: User
    user_id: str
    full_name: str | None = None
    email: str | None = None
    role: Role | None = None
    status: UserStatus | None = None


class UpdateUserHandler:
    def __init__(
        self,
        users: UserRepository,
        can_change_role: Callable[[str, Role], bool],
    ) -> None:
        self.users = users
        self.can_change_role = can_change_role

    def handle(
        self, command: UpdateUser
    ) -> Result[
        User,
        UserNotFound | SelfUpdateForbidden | EmailAlreadyExists | ProfileRoleConflict,
    ]:
        if command.user_id == command.actor.id and (
            command.role is not None or command.status is not None
        ):
            return Failure(SelfUpdateForbidden())

        user = self.users.get_user_by_id(command.user_id)
        if user is None:
            return Failure(UserNotFound())
        if (
            command.role is not None
            and command.role != user.role
            and not self.can_change_role(user.id, command.role)
        ):
            return Failure(ProfileRoleConflict())

        if (
            command.email is not None
            and command.email.lower() != user.email.lower()
            and self.users.get_user_by_email(command.email) is not None
        ):
            return Failure(EmailAlreadyExists())

        if command.full_name is not None:
            user.full_name = command.full_name
        if command.email is not None:
            user.email = command.email
        if command.role is not None:
            user.role = command.role
        if command.status is not None:
            user.status = command.status

        return Success(self.users.update_user(user))
