from collections.abc import Callable

from app.modules.auth.application.use_cases import AuthorizeRolesUseCase
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.types import Role
from app.modules.auth.presentation.http.dependencies_authenticate import CurrentUser
from app.modules.auth.presentation.http.errors import unwrap_result


def require_roles(*roles: Role) -> Callable[..., User]:
    """Allow only explicit roles; ADMIN has no implicit bypass."""
    if not roles:
        raise ValueError("At least one allowed role is required")
    use_case = AuthorizeRolesUseCase(*roles)

    def authorize(user: CurrentUser) -> User:
        return unwrap_result(use_case.execute(user))

    return authorize
