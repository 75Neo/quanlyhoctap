from app.modules.auth.application.errors import PermissionDenied
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.enums import Role
from app.shared.result import Err, Ok, Result


class AuthorizeRolesUseCase:
    def __init__(self, *roles: Role) -> None:
        self.roles = frozenset(roles)

    def execute(self, user: User) -> Result[User, PermissionDenied]:
        """Allow only explicit roles; ADMIN has no implicit bypass."""
        if user.role not in self.roles:
            return Err(PermissionDenied())
        return Ok(user)
