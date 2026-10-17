from uuid import UUID

from fastapi import APIRouter, Depends, Response, status

from app.modules.auth.application.dto import (
    ChangePasswordRequest,
    CreateUserRequest,
    LoginRequest,
    UpdateUserRequest,
)
from app.modules.auth.domain.enums import Role
from app.resources import ResourcesDependency

from .dependencies import (
    SESSION_COOKIE_NAME,
    ChangePasswordDependency,
    CreateUserDependency,
    CurrentUser,
    LoginDependency,
    LogoutDependency,
    OptionalSessionToken,
    UpdateUserDependency,
    require_roles,
    verify_request_origin,
)
from .errors import unwrap_result
from .schemas import (
    ChangePasswordBody,
    CreateUserBody,
    LoginBody,
    LoginResponse,
    UpdateUserBody,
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
    use_case: LoginDependency,
    resources: ResourcesDependency,
    response: Response,
) -> LoginResponse:
    result = unwrap_result(
        use_case.execute(LoginRequest(body.email, body.password.get_secret_value()))
    )
    response.headers["Cache-Control"] = "no-store"
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=result.access_token,
        max_age=result.expires_in,
        path="/",
        secure=resources.config.auth_cookie_secure,
        httponly=True,
        samesite="lax",
    )
    return LoginResponse(expires_in=result.expires_in)


@auth_router.get("/me", response_model=UserResponse)
def me(user: CurrentUser, response: Response) -> UserResponse:
    response.headers["Cache-Control"] = "no-store"
    return UserResponse.model_validate(user)


@auth_router.post(
    "/users",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(Role.ADMIN))],
)
def create_user(body: CreateUserBody, use_case: CreateUserDependency) -> UserResponse:
    user = unwrap_result(
        use_case.execute(
            CreateUserRequest(
                email=body.email,
                password=body.password.get_secret_value(),
                full_name=body.full_name,
                role=body.role,
            )
        )
    )
    return UserResponse.model_validate(user)


@auth_router.patch(
    "/users/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(require_roles(Role.ADMIN))],
)
def update_user(
    user_id: UUID,
    body: UpdateUserBody,
    use_case: UpdateUserDependency,
    admin: CurrentUser,
) -> UserResponse:
    user = unwrap_result(
        use_case.execute(
            admin,
            UpdateUserRequest(
                user_id=str(user_id),
                full_name=body.full_name,
                email=body.email,
                role=body.role,
                status=body.status,
            ),
        )
    )
    return UserResponse.model_validate(user)


@auth_router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    use_case: LogoutDependency,
    token: OptionalSessionToken,
    resources: ResourcesDependency,
) -> Response:
    unwrap_result(use_case.execute(token))
    return _cleared_session_response(resources.config.auth_cookie_secure)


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
    use_case: ChangePasswordDependency,
    user: CurrentUser,
    resources: ResourcesDependency,
) -> Response:
    unwrap_result(
        use_case.execute(
            user,
            ChangePasswordRequest(
                body.current_password.get_secret_value(),
                body.new_password.get_secret_value(),
            ),
        )
    )
    return _cleared_session_response(resources.config.auth_cookie_secure)
