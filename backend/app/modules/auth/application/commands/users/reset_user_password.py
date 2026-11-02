import logging
from dataclasses import dataclass, field

from returns.pipeline import is_successful
from returns.result import Failure, Result, Success

from app.modules.auth.application.errors import (
    AuthenticationUnavailable,
    PasswordUpdateConflict,
    PermissionDenied,
    UserNotFound,
)
from app.modules.auth.application.ports import PasswordService, SessionStore
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.repositories import UserRepository
from app.modules.auth.domain.types import Role

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class ResetUserPassword:
    actor: User
    user_id: str
    new_password: str = field(repr=False)


class ResetUserPasswordHandler:
    def __init__(
        self,
        users: UserRepository,
        sessions: SessionStore,
        passwords: PasswordService,
    ) -> None:
        self.users = users
        self.sessions = sessions
        self.passwords = passwords

    def handle(
        self, command: ResetUserPassword
    ) -> Result[
        None,
        PermissionDenied
        | UserNotFound
        | PasswordUpdateConflict
        | AuthenticationUnavailable,
    ]:
        if command.actor.role is not Role.ADMIN:
            return Failure(PermissionDenied())

        user = self.users.get_user_by_id(command.user_id)
        if user is None:
            return Failure(UserNotFound())

        def replace_password(
            new_hash: str,
        ) -> Result[None, PasswordUpdateConflict]:
            if not self.users.reset_password(user.id, user.password_hash, new_hash):
                return Failure(PasswordUpdateConflict())

            # Authentication also checks the current password fingerprint, so old
            # sessions cannot authenticate even if Redis cleanup fails.
            revoked = self.sessions.revoke_all(user.id)
            if not is_successful(revoked):
                logger.warning("Session cleanup failed after an admin password reset")
            return Success(None)

        hashed = self.passwords.hash(command.new_password)
        if not is_successful(hashed):
            return Failure(hashed.failure())
        return replace_password(hashed.unwrap())
