from datetime import UTC, datetime
from uuid import uuid4

from app.modules.auth.application.contracts import CreateUserRequest
from app.modules.auth.application.use_cases.errors import (
    AuthenticationUnavailable,
    EmailAlreadyExists,
)
from app.modules.auth.application.use_cases.ports import PasswordService
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.repositories import UserRepository
from app.modules.auth.domain.types import UserStatus
from app.shared.result import Err, Ok, Result


class CreateUserUseCase:
    def __init__(self, users: UserRepository, passwords: PasswordService) -> None:
        self.users = users
        self.passwords = passwords

    def execute(
        self, request: CreateUserRequest
    ) -> Result[User, EmailAlreadyExists | AuthenticationUnavailable]:
        if self.users.get_user_by_email(request.email) is not None:
            return Err(EmailAlreadyExists())

        now = datetime.now(UTC)
        return self.passwords.hash(request.password).and_then(
            lambda password_hash: Ok(
                self.users.add_user(
                    User(
                        id=str(uuid4()),
                        role=request.role,
                        email=request.email,
                        password_hash=password_hash,
                        full_name=request.full_name,
                        status=UserStatus.ACTIVE,
                        created_at=now,
                        updated_at=now,
                    )
                )
            )
        )
