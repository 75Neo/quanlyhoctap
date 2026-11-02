"""Reject a pending recovery request."""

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
)
from app.modules.auth.domain.entities.user import User
from app.modules.auth.domain.types import Role

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class RejectRecoveryRequest:
    actor: User
    request_id: str


class RejectRecoveryRequestHandler:
    def __init__(self, store: RecoveryStore) -> None:
        self.store = store

    def handle(self, command: RejectRecoveryRequest) -> Result[None, RecoveryError]:
        if command.actor.role is not Role.ADMIN:
            return Failure(PermissionDenied())
        try:
            if self.store.get(command.request_id) is None:
                return Failure(UserNotFound())
            return (
                Success(None)
                if self.store.reject(command.request_id, command.actor.id)
                else Failure(PasswordRecoveryConflict())
            )
        except RecoveryStoreUnavailable:
            return Failure(AuthenticationUnavailable())
