"""Authentication failures translated by the HTTP boundary."""

from dataclasses import dataclass

from app.core.sessions import AuthenticationUnavailable, InvalidSession


@dataclass(frozen=True, slots=True)
class InvalidCredentials:
    pass


@dataclass(frozen=True, slots=True)
class PermissionDenied:
    pass


type AuthError = (
    InvalidCredentials | InvalidSession | AuthenticationUnavailable | PermissionDenied
)
