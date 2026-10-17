from abc import ABC, abstractmethod

from app.modules.auth.domain.entities import User


class UserRepository(ABC):
    @abstractmethod
    def get_users(self, page: int, limit: int) -> list[User]:
        pass

    @abstractmethod
    def count_users(self) -> int:
        pass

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
