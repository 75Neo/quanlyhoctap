"""Admin-mediated password recovery; the application owns policy, Redis owns state."""

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from app.modules.auth.application.use_cases.errors import (
    AuthenticationUnavailable,
    InvalidRecoveryToken,
    PasswordRecoveryConflict,
    PasswordUpdateConflict,
    PermissionDenied,
    UserNotFound,
)
from app.modules.auth.application.use_cases.ports import PasswordService, SessionStore
from app.modules.auth.domain.entities.user import User
from app.modules.auth.domain.repositories.user_repository import UserRepository
from app.modules.auth.domain.types import Role, UserStatus
from app.shared.result import Err, Ok, Result

logger = logging.getLogger(__name__)


class RecoveryStoreUnavailable(Exception):
    """Infrastructure failure, mapped to a safe HTTP 503 at the use-case edge."""


@dataclass(frozen=True, slots=True)
class RecoveryTicket:
    id: str
    user_id: str
    email: str
    created_at: datetime
    status: str
    handled_by: str | None = None
    handled_at: datetime | None = None
    expires_at: datetime | None = None
    sent_by: str | None = None
    sent_at: datetime | None = None
    completed_at: datetime | None = None


class RecoveryStore(Protocol):
    def allow_request(self, email: str, client_ip: str) -> bool: ...

    def create(self, user_id: str, email: str) -> None: ...

    def list_page(
        self, page: int, limit: int, status: str | None
    ) -> tuple[list[RecoveryTicket], int]: ...

    def get(self, request_id: str) -> RecoveryTicket | None: ...

    def issue(self, request_id: str, actor_id: str) -> str | None: ...

    def reject(self, request_id: str, actor_id: str) -> bool: ...

    def mark_sent(self, request_id: str, actor_id: str) -> bool: ...

    def has_live_token(self, token: str) -> bool: ...

    def consume(self, token: str) -> RecoveryTicket | None: ...

    def complete(self, request_id: str) -> None: ...


type RecoveryError = (
    AuthenticationUnavailable
    | PermissionDenied
    | UserNotFound
    | PasswordRecoveryConflict
    | InvalidRecoveryToken
    | PasswordUpdateConflict
)


class PasswordRecoveryUseCases:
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

    def request(self, email: str, client_ip: str) -> Result[None, RecoveryError]:
        # Throttle before looking up accounts and always return the same public result.
        try:
            allowed = self.store.allow_request(email, client_ip)
            if allowed:
                user = self.users.get_user_by_email(email)
                if user is not None and user.status is UserStatus.ACTIVE:
                    self.store.create(user.id, user.email)
            return Ok(None)
        except RecoveryStoreUnavailable:
            return Err(AuthenticationUnavailable())

    def list_page(
        self, actor: User, page: int, limit: int, status: str | None
    ) -> Result[tuple[list[RecoveryTicket], int], RecoveryError]:
        if actor.role is not Role.ADMIN:
            return Err(PermissionDenied())
        try:
            return Ok(self.store.list_page(page, limit, status))
        except RecoveryStoreUnavailable:
            return Err(AuthenticationUnavailable())

    def issue(
        self, actor: User, request_id: str
    ) -> Result[tuple[RecoveryTicket, str], RecoveryError]:
        if actor.role is not Role.ADMIN:
            return Err(PermissionDenied())
        try:
            ticket = self.store.get(request_id)
            if ticket is None:
                return Err(UserNotFound())
            user = self.users.get_user_by_id(ticket.user_id)
            if (
                user is None
                or user.status is not UserStatus.ACTIVE
                or user.email.lower() != ticket.email.lower()
            ):
                return Err(PasswordRecoveryConflict())
            token = self.store.issue(request_id, actor.id)
            if token is None:
                return Err(PasswordRecoveryConflict())
            ticket = self.store.get(request_id)
            if ticket is None:
                return Err(PasswordRecoveryConflict())
            return Ok((ticket, token))
        except RecoveryStoreUnavailable:
            return Err(AuthenticationUnavailable())

    def reject(self, actor: User, request_id: str) -> Result[None, RecoveryError]:
        if actor.role is not Role.ADMIN:
            return Err(PermissionDenied())
        try:
            if self.store.get(request_id) is None:
                return Err(UserNotFound())
            return (
                Ok(None)
                if self.store.reject(request_id, actor.id)
                else Err(PasswordRecoveryConflict())
            )
        except RecoveryStoreUnavailable:
            return Err(AuthenticationUnavailable())

    def mark_sent(self, actor: User, request_id: str) -> Result[None, RecoveryError]:
        if actor.role is not Role.ADMIN:
            return Err(PermissionDenied())
        try:
            if self.store.get(request_id) is None:
                return Err(UserNotFound())
            return (
                Ok(None)
                if self.store.mark_sent(request_id, actor.id)
                else Err(PasswordRecoveryConflict())
            )
        except RecoveryStoreUnavailable:
            return Err(AuthenticationUnavailable())

    def complete(self, token: str, new_password: str) -> Result[None, RecoveryError]:
        # Reject arbitrary tokens before invoking the expensive password hasher.
        # Preflight does not consume the token, so hashing failures remain retryable.
        try:
            if not self.store.has_live_token(token):
                return Err(InvalidRecoveryToken())
        except RecoveryStoreUnavailable:
            return Err(AuthenticationUnavailable())
        hashed = self.passwords.hash(new_password)
        if hashed.is_err():
            return Err(AuthenticationUnavailable())
        new_hash = hashed.match(ok=lambda value: value, err=lambda _: "")
        # Consumption is atomic. Any failure after this point burns the token
        # so a link cannot be replayed following a partial password update.
        try:
            ticket = self.store.consume(token)
        except RecoveryStoreUnavailable:
            return Err(AuthenticationUnavailable())
        if ticket is None:
            return Err(InvalidRecoveryToken())
        user = self.users.get_user_by_id(ticket.user_id)
        if (
            user is None
            or user.status is not UserStatus.ACTIVE
            or user.email.lower() != ticket.email.lower()
        ):
            return Err(InvalidRecoveryToken())
        if not self.users.reset_password(user.id, user.password_hash, new_hash):
            return Err(PasswordUpdateConflict())
        # Credential fingerprints invalidate old sessions even if Redis cleanup fails.
        if self.sessions.revoke_all(user.id).is_err():
            logger.warning("Session cleanup failed after password recovery")
        try:
            self.store.complete(ticket.id)
        except RecoveryStoreUnavailable:
            logger.warning("Recovery audit update failed after password change")
        return Ok(None)
