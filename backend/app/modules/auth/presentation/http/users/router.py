"""HTTP routes for the auth module."""

from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from app.container import (
    ContainerDependency,
)
from app.modules.auth.application.commands.sessions.login import Login
from app.modules.auth.application.commands.sessions.logout import Logout
from app.modules.auth.application.commands.users.change_password import ChangePassword
from app.modules.auth.application.commands.users.create_user import CreateUser
from app.modules.auth.application.commands.users.reset_user_password import (
    ResetUserPassword,
)
from app.modules.auth.application.commands.users.update_user import UpdateUser
from app.modules.auth.application.queries.users.get_user import GetUser
from app.modules.auth.application.queries.users.list_users import ListUsers
from app.modules.auth.domain.types import Role, UserStatus
from app.modules.auth.presentation.http.dependencies import (
    SESSION_COOKIE_NAME,
    AuthenticatedUser,
    ChangePasswordDependency,
    CreateUserDependency,
    CurrentUser,
    GetUserDependency,
    ListUsersDependency,
    LoginDependency,
    LogoutDependency,
    OptionalSessionToken,
    ResetUserPasswordDependency,
    UpdateUserDependency,
    require_roles,
    verify_request_origin,
)
from app.modules.auth.presentation.http.errors import unwrap_result
from app.modules.auth.presentation.http.users.schemas import (
    ChangePasswordBody,
    CreateUserBody,
    LoginBody,
    LoginResponse,
    ResetUserPasswordBody,
    UpdateUserBody,
    UserListResponse,
    UserResponse,
)

auth_router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
    dependencies=[Depends(verify_request_origin)],
)


@auth_router.post("/login", response_model=LoginResponse)
def login(
    body: LoginBody,
    handler: LoginDependency,
    container: ContainerDependency,
    response: Response,
) -> LoginResponse:
    result = unwrap_result(
        handler.handle(Login(body.email, body.password.get_secret_value()))
    )
    response.headers["Cache-Control"] = "no-store"
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=result.access_token,
        max_age=result.expires_in,
        path="/",
        secure=container.config.auth_cookie_secure,
        httponly=True,
        samesite="lax",
    )
    return LoginResponse(expires_in=result.expires_in)


@auth_router.get("/me", response_model=UserResponse)
def me(user: AuthenticatedUser, response: Response) -> UserResponse:
    response.headers["Cache-Control"] = "no-store"
    return UserResponse.model_validate(user)


@auth_router.post(
    "/users",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(Role.ADMIN))],
)
def create_user(body: CreateUserBody, handler: CreateUserDependency) -> UserResponse:
    user = unwrap_result(
        handler.handle(
            CreateUser(
                email=body.email,
                password=body.password.get_secret_value(),
                full_name=body.full_name,
                role=body.role,
            )
        )
    )
    return UserResponse.model_validate(user)


@auth_router.get(
    "/users",
    response_model=UserListResponse,
    dependencies=[Depends(require_roles(Role.ADMIN))],
)
def list_users(
    handler: ListUsersDependency,
    response: Response,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None, max_length=254),
    status: UserStatus | None = None,
    role: Role | None = None,
) -> UserListResponse:
    listed = handler.handle(ListUsers(page, limit, search, status, role))
    response.headers["Cache-Control"] = "no-store"
    return UserListResponse(
        items=[UserResponse.model_validate(user) for user in listed.items],
        page=page,
        limit=limit,
        total=listed.total,
    )


@auth_router.get(
    "/users/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(require_roles(Role.ADMIN))],
)
def get_user(
    user_id: UUID, handler: GetUserDependency, response: Response
) -> UserResponse:
    response.headers["Cache-Control"] = "no-store"
    return UserResponse.model_validate(
        unwrap_result(handler.handle(GetUser(str(user_id))))
    )


@auth_router.patch(
    "/users/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(require_roles(Role.ADMIN))],
)
def update_user(
    user_id: UUID,
    body: UpdateUserBody,
    handler: UpdateUserDependency,
    admin: CurrentUser,
) -> UserResponse:
    user = unwrap_result(
        handler.handle(
            UpdateUser(
                admin,
                user_id=str(user_id),
                full_name=body.full_name,
                email=body.email,
                role=body.role,
                status=body.status,
            )
        )
    )
    return UserResponse.model_validate(user)


@auth_router.put(
    "/users/{user_id}/password",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles(Role.ADMIN))],
)
def reset_user_password(
    user_id: UUID,
    body: ResetUserPasswordBody,
    handler: ResetUserPasswordDependency,
    admin: CurrentUser,
) -> Response:
    unwrap_result(
        handler.handle(
            ResetUserPassword(
                admin,
                user_id=str(user_id),
                new_password=body.new_password.get_secret_value(),
            )
        )
    )
    return Response(status_code=204, headers={"Cache-Control": "no-store"})


@auth_router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    handler: LogoutDependency,
    token: OptionalSessionToken,
    container: ContainerDependency,
) -> Response:
    unwrap_result(handler.handle(Logout(token)))
    return _cleared_session_response(container.config.auth_cookie_secure)


def _cleared_session_response(secure: bool) -> Response:
    response = Response(status_code=204, headers={"Cache-Control": "no-store"})
    response.delete_cookie(
        key=SESSION_COOKIE_NAME,
        path="/",
        secure=secure,
        httponly=True,
        samesite="lax",
    )
    return response


@auth_router.post("/change-password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(
    body: ChangePasswordBody,
    handler: ChangePasswordDependency,
    user: CurrentUser,
    container: ContainerDependency,
) -> Response:
    unwrap_result(
        handler.handle(
            ChangePassword(
                user,
                body.current_password.get_secret_value(),
                body.new_password.get_secret_value(),
            )
        )
    )
    return _cleared_session_response(container.config.auth_cookie_secure)
