"""Ask an administrator to recover the password for an e-mail address."""

import logging
from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.auth.application.errors import (
    AuthenticationUnavailable,
    RecoveryError,
)
from app.modules.auth.application.ports import (
    RecoveryStore,
    RecoveryStoreUnavailable,
)
from app.modules.auth.domain.repositories.user_repository import UserRepository
from app.modules.auth.domain.types import UserStatus

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class RequestPasswordRecovery:
    email: str
    client_ip: str


class RequestPasswordRecoveryHandler:
    def __init__(self, users: UserRepository, store: RecoveryStore) -> None:
        self.users = users
        self.store = store

    def handle(self, command: RequestPasswordRecovery) -> Result[None, RecoveryError]:
        # Throttle before looking up accounts and always return the same public result.
        try:
            allowed = self.store.allow_request(command.email, command.client_ip)
            if allowed:
                user = self.users.get_user_by_email(command.email)
                if user is not None and user.status is UserStatus.ACTIVE:
                    self.store.create(user.id, user.email)
            return Success(None)
        except RecoveryStoreUnavailable:
            return Failure(AuthenticationUnavailable())
