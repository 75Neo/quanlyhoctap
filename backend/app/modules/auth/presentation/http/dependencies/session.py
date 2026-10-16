from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import APIKeyCookie

from app.resources import ResourcesDependency

SESSION_COOKIE_NAME = "auth_session"
_session_cookie = APIKeyCookie(name=SESSION_COOKIE_NAME, auto_error=False)
OptionalSessionToken = Annotated[str | None, Depends(_session_cookie)]


def verify_request_origin(request: Request, resources: ResourcesDependency) -> None:
    """Cookies are sent automatically, so unsafe requests must prove their origin."""
    if request.method in {"GET", "HEAD", "OPTIONS"}:
        return
    origin = request.headers.get("origin")
    same_origin = f"{request.url.scheme}://{request.url.netloc}"
    trusted_origins = resources.config.auth_trusted_origins
    if (
        origin is None
        or origin == "null"
        or origin not in [same_origin, *trusted_origins]
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Untrusted request origin",
            headers={"Cache-Control": "no-store"},
        )


def get_session_token(
    token: OptionalSessionToken,
    _origin: Annotated[None, Depends(verify_request_origin)],
) -> str:
    if token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"Cache-Control": "no-store"},
        )
    return token


SessionToken = Annotated[str, Depends(get_session_token)]
