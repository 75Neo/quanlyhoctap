from abc import ABC, abstractmethod

from app.modules.auth.domain.entities import User


class UserRepository(ABC):
    @abstractmethod
    def get_users(self, page: int, limit: int) -> list[User]:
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
    def get_user(self, user_id: str) -> User:
        pass
