from fastapi import HTTPException

from app.modules.auth.application.errors import (
    AuthenticationUnavailable,
    AuthError,
    InvalidCredentials,
    InvalidSession,
    PermissionDenied,
)
from app.shared.result import Ok, Result


def unwrap_result[T, E: AuthError](result: Result[T, E]) -> T:
    """Translate application error values into HTTP failures only at this boundary."""
    if isinstance(result, Ok):
        return result.value
    match result.error:
        case InvalidCredentials():
            raise HTTPException(
                status_code=401,
                detail="Invalid credentials",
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
        case AuthenticationUnavailable():
            raise HTTPException(
                status_code=503,
                detail="Authentication temporarily unavailable",
                headers={"Cache-Control": "no-store"},
            )
