"""FastAPI dependencies for the auth module: session guards and handler bundles.

``AuthenticatedUser`` resolves the session of any account that may sign in,
including a LOCKED one. ``CurrentUser`` additionally requires an ACTIVE account,
so every route that performs an action rejects locked accounts with 403.
"""

from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import APIKeyCookie

from app.container import ContainerDependency, SessionDependency
from app.modules.auth.application.commands import (
    AuthCommands,
    LecturerProfileCommands,
    RecoveryCommands,
    StudentProfileCommands,
)
from app.modules.auth.application.commands.sessions.login import LoginHandler
from app.modules.auth.application.commands.sessions.logout import LogoutHandler
from app.modules.auth.application.commands.users.change_password import (
    ChangePasswordHandler,
)
from app.modules.auth.application.commands.users.create_user import CreateUserHandler
from app.modules.auth.application.commands.users.reset_user_password import (
    ResetUserPasswordHandler,
)
from app.modules.auth.application.commands.users.update_user import UpdateUserHandler
from app.modules.auth.application.queries import (
    AuthQueries,
    LecturerProfileQueries,
    RecoveryQueries,
    StudentProfileQueries,
)
from app.modules.auth.application.queries.sessions.authenticate import Authenticate
from app.modules.auth.application.queries.sessions.authorize_roles import (
    AuthorizeRoles,
    AuthorizeRolesHandler,
)
from app.modules.auth.application.queries.sessions.ensure_active_account import (
    EnsureActiveAccount,
    EnsureActiveAccountHandler,
)
from app.modules.auth.application.queries.users.get_user import GetUserHandler
from app.modules.auth.application.queries.users.list_users import ListUsersHandler
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.types import Role
from app.modules.auth.presentation.http.errors import unwrap_result

SESSION_COOKIE_NAME = "auth_session"
_session_cookie = APIKeyCookie(name=SESSION_COOKIE_NAME, auto_error=False)
OptionalSessionToken = Annotated[str | None, Depends(_session_cookie)]


def verify_request_origin(request: Request, container: ContainerDependency) -> None:
    """Cookies are sent automatically, so unsafe requests must prove their origin."""
    if request.method in {"GET", "HEAD", "OPTIONS"}:
        return
    origin = request.headers.get("origin")
    same_origin = f"{request.url.scheme}://{request.url.netloc}"
    trusted_origins = container.config.auth_trusted_origins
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


def get_student_profile_commands(
    container: ContainerDependency, session: SessionDependency
) -> StudentProfileCommands:
    return container.student_profile_commands(session)


StudentProfileCommandsDependency = Annotated[
    StudentProfileCommands, Depends(get_student_profile_commands)
]


def get_student_profile_queries(
    container: ContainerDependency, session: SessionDependency
) -> StudentProfileQueries:
    return container.student_profile_queries(session)


StudentProfileQueriesDependency = Annotated[
    StudentProfileQueries, Depends(get_student_profile_queries)
]


def get_lecturer_profile_commands(
    container: ContainerDependency, session: SessionDependency
) -> LecturerProfileCommands:
    return container.lecturer_profile_commands(session)


LecturerProfileCommandsDependency = Annotated[
    LecturerProfileCommands, Depends(get_lecturer_profile_commands)
]


def get_lecturer_profile_queries(
    container: ContainerDependency, session: SessionDependency
) -> LecturerProfileQueries:
    return container.lecturer_profile_queries(session)


LecturerProfileQueriesDependency = Annotated[
    LecturerProfileQueries, Depends(get_lecturer_profile_queries)
]


def get_auth_commands(
    container: ContainerDependency, session: SessionDependency
) -> AuthCommands:
    return container.auth_commands(session)


AuthCommandsDependency = Annotated[AuthCommands, Depends(get_auth_commands)]


def get_auth_queries(
    container: ContainerDependency, session: SessionDependency
) -> AuthQueries:
    return container.auth_queries(session)


AuthQueriesDependency = Annotated[AuthQueries, Depends(get_auth_queries)]


def get_recovery_commands(
    container: ContainerDependency, session: SessionDependency
) -> RecoveryCommands:
    return container.recovery_commands(session)


RecoveryCommandsDependency = Annotated[RecoveryCommands, Depends(get_recovery_commands)]


def get_recovery_queries(
    container: ContainerDependency, session: SessionDependency
) -> RecoveryQueries:
    return container.recovery_queries(session)


RecoveryQueriesDependency = Annotated[RecoveryQueries, Depends(get_recovery_queries)]


def get_authenticated_user(queries: AuthQueriesDependency, token: SessionToken) -> User:
    """The session's user, which may be LOCKED; only for viewing the own account."""
    return unwrap_result(queries.authenticate.handle(Authenticate(token)))


AuthenticatedUser = Annotated[User, Depends(get_authenticated_user)]

_ensure_active = EnsureActiveAccountHandler()


def get_current_user(user: AuthenticatedUser) -> User:
    """The session's user, provided the account is ACTIVE."""
    return unwrap_result(_ensure_active.handle(EnsureActiveAccount(user)))


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_roles(*roles: Role) -> Callable[..., User]:
    """Allow only explicit roles; ADMIN has no implicit bypass."""
    if not roles:
        raise ValueError("At least one allowed role is required")
    handler = AuthorizeRolesHandler(*roles)

    def authorize(user: CurrentUser) -> User:
        return unwrap_result(handler.handle(AuthorizeRoles(user)))

    return authorize


def get_login_handler(commands: AuthCommandsDependency) -> LoginHandler:
    return commands.login


LoginDependency = Annotated[LoginHandler, Depends(get_login_handler)]


def get_logout_handler(commands: AuthCommandsDependency) -> LogoutHandler:
    return commands.logout


LogoutDependency = Annotated[LogoutHandler, Depends(get_logout_handler)]


def get_change_password_handler(
    commands: AuthCommandsDependency,
) -> ChangePasswordHandler:
    return commands.change_password


ChangePasswordDependency = Annotated[
    ChangePasswordHandler, Depends(get_change_password_handler)
]


def get_create_user_handler(commands: AuthCommandsDependency) -> CreateUserHandler:
    return commands.create_user


CreateUserDependency = Annotated[CreateUserHandler, Depends(get_create_user_handler)]


def get_update_user_handler(commands: AuthCommandsDependency) -> UpdateUserHandler:
    return commands.update_user


UpdateUserDependency = Annotated[UpdateUserHandler, Depends(get_update_user_handler)]


def get_reset_user_password_handler(
    commands: AuthCommandsDependency,
) -> ResetUserPasswordHandler:
    return commands.reset_user_password


ResetUserPasswordDependency = Annotated[
    ResetUserPasswordHandler, Depends(get_reset_user_password_handler)
]


def get_get_user_handler(queries: AuthQueriesDependency) -> GetUserHandler:
    return queries.get_user


GetUserDependency = Annotated[GetUserHandler, Depends(get_get_user_handler)]


def get_list_users_handler(queries: AuthQueriesDependency) -> ListUsersHandler:
    return queries.list_users


ListUsersDependency = Annotated[ListUsersHandler, Depends(get_list_users_handler)]
