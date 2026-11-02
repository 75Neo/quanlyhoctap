"""Issue a one-time reset link for a pending recovery request."""

import logging
from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.auth.application.errors import (
    AuthenticationUnavailable,
    PasswordRecoveryConflict,
    PermissionDenied,
    RecoveryError,
    UserNotFound,
)
from app.modules.auth.application.ports import (
    RecoveryStore,
    RecoveryStoreUnavailable,
    RecoveryTicket,
)
from app.modules.auth.domain.entities.user import User
from app.modules.auth.domain.repositories.user_repository import UserRepository
from app.modules.auth.domain.types import Role, UserStatus

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class IssueRecoveryLink:
    actor: User
    request_id: str


class IssueRecoveryLinkHandler:
    def __init__(self, users: UserRepository, store: RecoveryStore) -> None:
        self.users = users
        self.store = store

    def handle(
        self, command: IssueRecoveryLink
    ) -> Result[tuple[RecoveryTicket, str], RecoveryError]:
        if command.actor.role is not Role.ADMIN:
            return Failure(PermissionDenied())
        try:
            ticket = self.store.get(command.request_id)
            if ticket is None:
                return Failure(UserNotFound())
            user = self.users.get_user_by_id(ticket.user_id)
            if (
                user is None
                or user.status is not UserStatus.ACTIVE
                or user.email.lower() != ticket.email.lower()
            ):
                return Failure(PasswordRecoveryConflict())
            token = self.store.issue(command.request_id, command.actor.id)
            if token is None:
                return Failure(PasswordRecoveryConflict())
            ticket = self.store.get(command.request_id)
            if ticket is None:
                return Failure(PasswordRecoveryConflict())
            return Success((ticket, token))
        except RecoveryStoreUnavailable:
            return Failure(AuthenticationUnavailable())
