from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.auth.application.errors import PermissionDenied
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.types import Role


@dataclass(frozen=True, slots=True)
class AuthorizeRoles:
    user: User


class AuthorizeRolesHandler:
    def __init__(self, *roles: Role) -> None:
        self.roles = frozenset(roles)

    def handle(self, query: AuthorizeRoles) -> Result[User, PermissionDenied]:
        """Allow only explicit roles; ADMIN has no implicit bypass."""
        if query.user.role not in self.roles:
            return Failure(PermissionDenied())
        return Success(query.user)
