from app.modules.auth.presentation.http.dependencies_authenticate import (
    AuthenticateDependency,
    CurrentUser,
    get_authenticate_use_case,
    get_current_user,
)
from app.modules.auth.presentation.http.dependencies_authorize_roles import (
    require_roles,
)
from app.modules.auth.presentation.http.dependencies_change_password import (
    ChangePasswordDependency,
    get_change_password_use_case,
)
from app.modules.auth.presentation.http.dependencies_create_user import (
    CreateUserDependency,
    get_create_user_use_case,
)
from app.modules.auth.presentation.http.dependencies_database import get_session
from app.modules.auth.presentation.http.dependencies_get_user import (
    GetUserDependency,
    get_get_user_use_case,
)
from app.modules.auth.presentation.http.dependencies_list_users import (
    ListUsersDependency,
    get_list_users_use_case,
)
from app.modules.auth.presentation.http.dependencies_login import (
    LoginDependency,
    get_login_use_case,
)
from app.modules.auth.presentation.http.dependencies_logout import (
    LogoutDependency,
    get_logout_use_case,
)
from app.modules.auth.presentation.http.dependencies_reset_user_password import (
    ResetUserPasswordDependency,
    get_reset_user_password_use_case,
)
from app.modules.auth.presentation.http.dependencies_session import (
    SESSION_COOKIE_NAME,
    OptionalSessionToken,
    SessionToken,
    get_session_token,
    verify_request_origin,
)
from app.modules.auth.presentation.http.dependencies_update_user import (
    UpdateUserDependency,
    get_update_user_use_case,
)
from app.modules.auth.presentation.http.dependencies_use_cases import (
    AuthUseCasesDependency,
    get_auth_use_cases,
)
from app.modules.auth.presentation.http.router import (
    auth_router,
    lecturer_router,
    student_router,
)

__all__ = [
    "SESSION_COOKIE_NAME",
    "AuthUseCasesDependency",
    "AuthenticateDependency",
    "ChangePasswordDependency",
    "CreateUserDependency",
    "CurrentUser",
    "GetUserDependency",
    "ListUsersDependency",
    "LoginDependency",
    "LogoutDependency",
    "OptionalSessionToken",
    "ResetUserPasswordDependency",
    "SessionToken",
    "UpdateUserDependency",
    "auth_router",
    "get_auth_use_cases",
    "get_authenticate_use_case",
    "get_change_password_use_case",
    "get_create_user_use_case",
    "get_current_user",
    "get_get_user_use_case",
    "get_list_users_use_case",
    "get_login_use_case",
    "get_logout_use_case",
    "get_reset_user_password_use_case",
    "get_session",
    "get_session_token",
    "get_update_user_use_case",
    "lecturer_router",
    "require_roles",
    "student_router",
    "verify_request_origin",
]
