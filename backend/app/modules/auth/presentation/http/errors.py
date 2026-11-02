from typing import NoReturn

from fastapi import HTTPException
from returns.pipeline import is_successful
from returns.result import Result

from app.modules.auth.application.errors import (
    AccountLocked,
    AuthenticationUnavailable,
    AuthError,
    EmailAlreadyExists,
    InvalidCredentials,
    InvalidRecoveryToken,
    InvalidSession,
    PasswordRecoveryConflict,
    PasswordUpdateConflict,
    PermissionDenied,
    ProfileRoleConflict,
    SelfUpdateForbidden,
    UserNotFound,
)


def unwrap_result[T, E: AuthError](result: Result[T, E]) -> T:
    """Translate application error values into HTTP failures only at this boundary."""
    if is_successful(result):
        return result.unwrap()
    return _raise_http_error(result.failure())


def _raise_http_error(error: AuthError) -> NoReturn:
    match error:
        case InvalidCredentials():
            raise HTTPException(
                status_code=401,
                detail="Invalid credentials",
                headers={"Cache-Control": "no-store"},
            )
        case AccountLocked():
            raise HTTPException(
                status_code=403,
                detail="Account locked",
                headers={"Cache-Control": "no-store"},
            )
        case InvalidSession():
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired session",
                headers={"Cache-Control": "no-store"},
            )
        case PermissionDenied():
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        case EmailAlreadyExists():
            raise HTTPException(status_code=409, detail="Email already registered")
        case UserNotFound():
            raise HTTPException(status_code=404, detail="User not found")
        case PasswordUpdateConflict():
            raise HTTPException(status_code=409, detail="Password could not be updated")
        case PasswordRecoveryConflict():
            raise HTTPException(
                status_code=409, detail="Recovery request is no longer pending or valid"
            )
        case InvalidRecoveryToken():
            raise HTTPException(
                status_code=400,
                detail="Invalid, expired, or already used recovery link",
                headers={"Cache-Control": "no-store"},
            )
        case SelfUpdateForbidden():
            raise HTTPException(
                status_code=403,
                detail="Administrators cannot change their own role or status",
            )
        case ProfileRoleConflict():
            raise HTTPException(
                status_code=409,
                detail="Remove the existing student or lecturer profile before changing role",
            )
        case AuthenticationUnavailable():
            raise HTTPException(
                status_code=503,
                detail="Authentication temporarily unavailable",
                headers={"Cache-Control": "no-store"},
            )
