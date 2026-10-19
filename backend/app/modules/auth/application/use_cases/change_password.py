import logging

from app.modules.auth.application.contracts import ChangePasswordRequest
from app.modules.auth.application.use_cases.errors import (
    AuthenticationUnavailable,
    InvalidCredentials,
)
from app.modules.auth.application.use_cases.ports import PasswordService, SessionStore
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.repositories import UserRepository
from app.shared.result import Err, Ok, Result

logger = logging.getLogger(__name__)


class ChangePasswordUseCase:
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
        self, user: User, request: ChangePasswordRequest
    ) -> Result[None, InvalidCredentials | AuthenticationUnavailable]:
        if not self.passwords.verify(request.current_password, user.password_hash):
            return Err(InvalidCredentials())

        def replace_password(
            new_hash: str,
        ) -> Result[None, InvalidCredentials | AuthenticationUnavailable]:
            if not self.users.replace_password(user.id, user.password_hash, new_hash):
                return Err(InvalidCredentials())
            # A failure here still leaves old sessions invalid: authentication compares
            # their credential fingerprint with the freshly loaded database password.
            revoked = self.sessions.revoke_all(user.id)
            if revoked.is_err():
                logger.warning(
                    "Session cleanup failed after a committed password change"
                )
            return Ok(None)

        return self.passwords.hash(request.new_password).and_then(replace_password)
