from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from returns.result import Result

from app.core.sessions import AuthenticationUnavailable, AuthSession


class PasswordService(Protocol):
    def verify(self, password: str, password_hash: str | None) -> bool: ...

    def hash(self, password: str) -> Result[str, AuthenticationUnavailable]: ...


class SessionStore(Protocol):
    def get_version(self, user_id: str) -> Result[int, AuthenticationUnavailable]: ...

    def create(
        self, token_hash: str, session: AuthSession, ttl_seconds: int
    ) -> Result[bool, AuthenticationUnavailable]: ...

    def get(
        self, token_hash: str
    ) -> Result[AuthSession | None, AuthenticationUnavailable]: ...

    def delete(
        self, token_hash: str, user_id: str
    ) -> Result[None, AuthenticationUnavailable]: ...

    def revoke_all(self, user_id: str) -> Result[None, AuthenticationUnavailable]: ...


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
        self, page: int, limit: int, status: str | None, search: str | None = None
    ) -> tuple[list[RecoveryTicket], int]: ...

    def get(self, request_id: str) -> RecoveryTicket | None: ...

    def issue(self, request_id: str, actor_id: str) -> str | None: ...

    def reject(self, request_id: str, actor_id: str) -> bool: ...

    def mark_sent(self, request_id: str, actor_id: str) -> bool: ...

    def has_live_token(self, token: str) -> bool: ...

    def consume(self, token: str) -> RecoveryTicket | None: ...

    def complete(self, request_id: str) -> None: ...
