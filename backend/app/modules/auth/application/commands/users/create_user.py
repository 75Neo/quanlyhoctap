from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import uuid4

from returns.result import Failure, Result, Success

from app.modules.auth.application.errors import (
    AuthenticationUnavailable,
    EmailAlreadyExists,
)
from app.modules.auth.application.ports import PasswordService
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.repositories import UserRepository
from app.modules.auth.domain.types import Role, UserStatus


@dataclass(frozen=True, slots=True)
class CreateUser:
    email: str
    password: str = field(repr=False)
    full_name: str
    role: Role


class CreateUserHandler:
    def __init__(self, users: UserRepository, passwords: PasswordService) -> None:
        self.users = users
        self.passwords = passwords

    def handle(
        self, command: CreateUser
    ) -> Result[User, EmailAlreadyExists | AuthenticationUnavailable]:
        if self.users.get_user_by_email(command.email) is not None:
            return Failure(EmailAlreadyExists())

        now = datetime.now(UTC)
        return self.passwords.hash(command.password).bind(
            lambda password_hash: Success(
                self.users.add_user(
                    User(
                        id=str(uuid4()),
                        role=command.role,
                        email=command.email,
                        password_hash=password_hash,
                        full_name=command.full_name,
                        status=UserStatus.ACTIVE,
                        created_at=now,
                        updated_at=now,
                    )
                )
            )
        )
