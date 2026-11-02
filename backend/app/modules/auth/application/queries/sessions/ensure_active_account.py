"""Gate every action behind an ACTIVE account; LOCKED accounts may only sign in."""

from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.auth.application.errors import AccountLocked
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.types import UserStatus


@dataclass(frozen=True, slots=True)
class EnsureActiveAccount:
    user: User


class EnsureActiveAccountHandler:
    def handle(self, query: EnsureActiveAccount) -> Result[User, AccountLocked]:
        if query.user.status is not UserStatus.ACTIVE:
            return Failure(AccountLocked())
        return Success(query.user)
