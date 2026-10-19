from typing import Protocol

from app.core.sessions import AuthenticationUnavailable, AuthSession
from app.shared.result import Result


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
