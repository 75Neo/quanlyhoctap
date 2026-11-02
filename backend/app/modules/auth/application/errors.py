"""Authentication failures translated by the HTTP boundary."""

from dataclasses import dataclass

from app.core.sessions import AuthenticationUnavailable, InvalidSession


@dataclass(frozen=True, slots=True)
class InvalidCredentials:
    pass


@dataclass(frozen=True, slots=True)
class PermissionDenied:
    pass


@dataclass(frozen=True, slots=True)
class EmailAlreadyExists:
    pass


@dataclass(frozen=True, slots=True)
class UserNotFound:
    pass


@dataclass(frozen=True, slots=True)
class PasswordUpdateConflict:
    pass


@dataclass(frozen=True, slots=True)
class SelfUpdateForbidden:
    pass


@dataclass(frozen=True, slots=True)
class ProfileRoleConflict:
    pass


@dataclass(frozen=True, slots=True)
class PasswordRecoveryConflict:
    pass


@dataclass(frozen=True, slots=True)
class InvalidRecoveryToken:
    pass


@dataclass(frozen=True, slots=True)
class AccountLocked:
    """The account may sign in and view itself but cannot perform actions."""


type AuthError = (
    InvalidCredentials
    | AccountLocked
    | InvalidSession
    | AuthenticationUnavailable
    | PermissionDenied
    | EmailAlreadyExists
    | UserNotFound
    | PasswordUpdateConflict
    | SelfUpdateForbidden
    | ProfileRoleConflict
    | PasswordRecoveryConflict
    | InvalidRecoveryToken
)


type RecoveryError = (
    AuthenticationUnavailable
    | PermissionDenied
    | UserNotFound
    | PasswordRecoveryConflict
    | InvalidRecoveryToken
    | PasswordUpdateConflict
)
