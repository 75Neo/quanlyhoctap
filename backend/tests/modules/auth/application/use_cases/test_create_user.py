from collections.abc import Sequence
from datetime import UTC, datetime

from app.modules.auth.application.contracts import CreateUserRequest
from app.modules.auth.application.use_cases import CreateUserUseCase
from app.modules.auth.application.use_cases.errors import (
    AuthenticationUnavailable,
    EmailAlreadyExists,
)
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.repositories import UserRepository
from app.modules.auth.domain.types import Role, UserStatus
from app.shared.result import Err, Ok, Result
from tests.helpers import expect_err, expect_ok


class _StubUserRepository(UserRepository):
    def __init__(self, users: Sequence[User] = ()) -> None:
        self.users = list(users)

    def get_user_by_email(self, email: str) -> User | None:
        return next(
            (user for user in self.users if user.email.lower() == email.lower()),
            None,
        )

    def add_user(self, user: User) -> User:
        self.users.append(user)
        return user

    def get_users(self, page: int, limit: int) -> list[User]:
        raise NotImplementedError

    def count_users(self) -> int:
        raise NotImplementedError

    def remove_user(self, user: User) -> User:
        raise NotImplementedError

    def update_user(self, user: User) -> User:
        raise NotImplementedError

    def get_user_by_id(self, user_id: str) -> User | None:
        raise NotImplementedError

    def replace_password(self, user_id: str, expected_hash: str, new_hash: str) -> bool:
        raise NotImplementedError

    def reset_password(self, user_id: str, expected_hash: str, new_hash: str) -> bool:
        raise NotImplementedError


class _StubPasswordService:
    def __init__(
        self, hashed: Result[str, AuthenticationUnavailable] | None = None
    ) -> None:
        self.hashed = hashed if hashed is not None else Ok("hashed")
        self.hash_calls = 0

    def verify(self, password: str, password_hash: str | None) -> bool:
        return False

    def hash(self, password: str) -> Result[str, AuthenticationUnavailable]:
        self.hash_calls += 1
        return self.hashed


def _existing_user(email: str) -> User:
    now = datetime.now(UTC)
    return User(
        id="6f1a8f3e-0f2b-4c1d-9a3e-1b2c3d4e5f60",
        role=Role.STUDENT,
        email=email,
        password_hash="existing-hash",
        full_name="Existing User",
        status=UserStatus.ACTIVE,
        created_at=now,
        updated_at=now,
    )


def _request(
    email: str = "sv@husc.edu.vn", role: Role = Role.STUDENT
) -> CreateUserRequest:
    return CreateUserRequest(email, "plain-password", "Nguyen Van A", role)


def test_creates_active_user_with_hashed_password() -> None:
    users = _StubUserRepository()
    passwords = _StubPasswordService()

    result = CreateUserUseCase(users, passwords).execute(_request())

    created = expect_ok(result)
    assert created.role is Role.STUDENT
    assert created.email == "sv@husc.edu.vn"
    assert created.full_name == "Nguyen Van A"
    assert created.status is UserStatus.ACTIVE
    assert created.password_hash == "hashed"
    assert created.password_hash != "plain-password"
    assert created.created_at.tzinfo is not None
    assert users.users == [created]
    assert passwords.hash_calls == 1


def test_rejects_duplicate_email_before_hashing() -> None:
    existing = _existing_user("SV@HUSC.EDU.VN")
    users = _StubUserRepository([existing])
    passwords = _StubPasswordService()

    result = CreateUserUseCase(users, passwords).execute(_request(role=Role.LECTURER))

    error = expect_err(result)
    assert isinstance(error, EmailAlreadyExists)
    assert users.users == [existing]
    assert passwords.hash_calls == 0


def test_propagates_hashing_failure_without_creating() -> None:
    users = _StubUserRepository()
    passwords = _StubPasswordService(Err(AuthenticationUnavailable()))

    result = CreateUserUseCase(users, passwords).execute(_request())

    error = expect_err(result)
    assert isinstance(error, AuthenticationUnavailable)
    assert users.users == []
