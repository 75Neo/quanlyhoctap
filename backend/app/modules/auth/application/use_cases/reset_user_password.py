import logging

from app.modules.auth.application.contracts import ResetUserPasswordRequest
from app.modules.auth.application.use_cases.errors import (
    AuthenticationUnavailable,
    PasswordUpdateConflict,
    PermissionDenied,
    UserNotFound,
)
from app.modules.auth.application.use_cases.ports import PasswordService, SessionStore
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.repositories import UserRepository
from app.modules.auth.domain.types import Role
from app.shared.result import Err, Ok, Result

logger = logging.getLogger(__name__)


class ResetUserPasswordUseCase:
    def __init__(
        self,
        users: UserRepository,
        sessions: SessionStore,
        passwords: PasswordService,
    ) -> None:
        self.users = users
        self.sessions = sessions
        self.passwords = passwords

    def execute(
        self, actor: User, request: ResetUserPasswordRequest
    ) -> Result[
        None,
        PermissionDenied
        | UserNotFound
        | PasswordUpdateConflict
        | AuthenticationUnavailable,
    ]:
        if actor.role is not Role.ADMIN:
            return Err(PermissionDenied())

        user = self.users.get_user_by_id(request.user_id)
        if user is None:
            return Err(UserNotFound())

        def replace_password(
            new_hash: str,
        ) -> Result[None, PasswordUpdateConflict]:
            if not self.users.reset_password(user.id, user.password_hash, new_hash):
                return Err(PasswordUpdateConflict())

            # Authentication also checks the current password fingerprint, so old
            # sessions cannot authenticate even if Redis cleanup fails.
            revoked = self.sessions.revoke_all(user.id)
            if revoked.is_err():
                logger.warning("Session cleanup failed after an admin password reset")
            return Ok(None)

        return self.passwords.hash(request.new_password).and_then(replace_password)
