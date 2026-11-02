"""Set a new password with a valid reset link."""

import logging
from dataclasses import dataclass, field

from returns.pipeline import is_successful
from returns.result import Failure, Result, Success

from app.modules.auth.application.errors import (
    AuthenticationUnavailable,
    InvalidRecoveryToken,
    PasswordUpdateConflict,
    RecoveryError,
)
from app.modules.auth.application.ports import (
    PasswordService,
    RecoveryStore,
    RecoveryStoreUnavailable,
    SessionStore,
)
from app.modules.auth.domain.repositories.user_repository import UserRepository
from app.modules.auth.domain.types import UserStatus

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class CompletePasswordRecovery:
    token: str = field(repr=False)
    new_password: str = field(repr=False)


class CompletePasswordRecoveryHandler:
    def __init__(
        self,
        users: UserRepository,
        sessions: SessionStore,
        passwords: PasswordService,
        store: RecoveryStore,
    ) -> None:
        self.users = users
        self.sessions = sessions
        self.passwords = passwords
        self.store = store

    def handle(self, command: CompletePasswordRecovery) -> Result[None, RecoveryError]:
        # Reject arbitrary tokens before invoking the expensive password hasher.
        # Preflight does not consume the command.token, so hashing failures remain retryable.
        try:
            if not self.store.has_live_token(command.token):
                return Failure(InvalidRecoveryToken())
        except RecoveryStoreUnavailable:
            return Failure(AuthenticationUnavailable())
        hashed = self.passwords.hash(command.new_password)
        if not is_successful(hashed):
            return Failure(AuthenticationUnavailable())
        new_hash = hashed.unwrap()
        # Consumption is atomic. Any failure after this point burns the command.token
        # so a link cannot be replayed following a partial password update.
        try:
            ticket = self.store.consume(command.token)
        except RecoveryStoreUnavailable:
            return Failure(AuthenticationUnavailable())
        if ticket is None:
            return Failure(InvalidRecoveryToken())
        user = self.users.get_user_by_id(ticket.user_id)
        if (
            user is None
            or user.status is not UserStatus.ACTIVE
            or user.email.lower() != ticket.email.lower()
        ):
            return Failure(InvalidRecoveryToken())
        if not self.users.reset_password(user.id, user.password_hash, new_hash):
            return Failure(PasswordUpdateConflict())
        # Credential fingerprints invalidate old sessions even if Redis cleanup fails.
        if not is_successful(self.sessions.revoke_all(user.id)):
            logger.warning("Session cleanup failed after password recovery")
        try:
            self.store.complete(ticket.id)
        except RecoveryStoreUnavailable:
            logger.warning("Recovery audit update failed after password change")
        return Success(None)
