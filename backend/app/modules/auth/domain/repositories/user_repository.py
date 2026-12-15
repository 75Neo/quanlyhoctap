from abc import ABC, abstractmethod
from typing import Protocol

from app.modules.auth.domain.entities import User
from app.modules.auth.domain.types.role import Role
from app.modules.auth.domain.types.user_status import UserStatus


class UserListRepository(Protocol):
    def get_users(
        self,
        page: int,
        limit: int,
        *,
        search: str | None = None,
        status: UserStatus | None = None,
        role: Role | None = None,
    ) -> list[User]: ...

    def count_users(
        self,
        *,
        search: str | None = None,
        status: UserStatus | None = None,
        role: Role | None = None,
    ) -> int: ...


class UserRepository(ABC):
    @abstractmethod
    def add_user(self, user: User) -> User:
        pass

    @abstractmethod
    def remove_user(self, user: User) -> User:
        pass

    @abstractmethod
    def update_user(self, user: User) -> User:
        pass

    @abstractmethod
    def get_user_by_id(self, user_id: str) -> User | None:
        pass

    @abstractmethod
    def get_user_by_email(self, email: str) -> User | None:
        pass

    @abstractmethod
    def replace_password(self, user_id: str, expected_hash: str, new_hash: str) -> bool:
        """Change an active user's password only if the old hash still matches."""

    @abstractmethod
    def reset_password(self, user_id: str, expected_hash: str, new_hash: str) -> bool:
        """Reset a user's password regardless of account status, if the hash matches."""
