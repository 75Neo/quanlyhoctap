import logging
from dataclasses import dataclass, field

from returns.pipeline import is_successful
from returns.result import Failure, Result, Success

from app.modules.auth.application.errors import (
    AuthenticationUnavailable,
    InvalidCredentials,
)
from app.modules.auth.application.ports import PasswordService, SessionStore
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.repositories import UserRepository

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class ChangePassword:
    user: User
    current_password: str = field(repr=False)
    new_password: str = field(repr=False)


class ChangePasswordHandler:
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
        self, command: ChangePassword
    ) -> Result[None, InvalidCredentials | AuthenticationUnavailable]:
        if not self.passwords.verify(
            command.current_password, command.user.password_hash
        ):
            return Failure(InvalidCredentials())

        def replace_password(
            new_hash: str,
        ) -> Result[None, InvalidCredentials | AuthenticationUnavailable]:
            if not self.users.replace_password(
                command.user.id, command.user.password_hash, new_hash
            ):
                return Failure(InvalidCredentials())
            # A failure here still leaves old sessions invalid: authentication compares
            # their credential fingerprint with the freshly loaded database password.
            revoked = self.sessions.revoke_all(command.user.id)
            if not is_successful(revoked):
                logger.warning(
                    "Session cleanup failed after a committed password change"
                )
            return Success(None)

        hashed = self.passwords.hash(command.new_password)
        if not is_successful(hashed):
            return Failure(hashed.failure())
        return replace_password(hashed.unwrap())
