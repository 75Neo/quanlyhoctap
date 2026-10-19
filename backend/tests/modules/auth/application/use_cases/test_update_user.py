from collections.abc import Sequence
from datetime import UTC, datetime

from app.modules.auth.application.contracts import UpdateUserRequest
from app.modules.auth.application.use_cases import UpdateUserUseCase
from app.modules.auth.application.use_cases.errors import (
    EmailAlreadyExists,
    SelfUpdateForbidden,
    UserNotFound,
)
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.repositories import UserRepository
from app.modules.auth.domain.types import Role, UserStatus
from tests.helpers import expect_err, expect_ok


class _StubUserRepository(UserRepository):
    def __init__(self, users: Sequence[User] = ()) -> None:
        self.users = list(users)

    def get_user_by_id(self, user_id: str) -> User | None:
        return next((user for user in self.users if user.id == user_id), None)

    def get_user_by_email(self, email: str) -> User | None:
        return next(
            (user for user in self.users if user.email.lower() == email.lower()),
            None,
        )

    def update_user(self, user: User) -> User:
        for index, existing in enumerate(self.users):
            if existing.id == user.id:
                self.users[index] = user
                return user
        raise LookupError(f"User {user.id} not found")

    def get_users(self, page: int, limit: int) -> list[User]:
        raise NotImplementedError

    def count_users(self) -> int:
        raise NotImplementedError

    def add_user(self, user: User) -> User:
        raise NotImplementedError

    def remove_user(self, user: User) -> User:
        raise NotImplementedError

    def replace_password(self, user_id: str, expected_hash: str, new_hash: str) -> bool:
        raise NotImplementedError

    def reset_password(self, user_id: str, expected_hash: str, new_hash: str) -> bool:
        raise NotImplementedError


def _user(
    user_id: str = "6f1a8f3e-0f2b-4c1d-9a3e-1b2c3d4e5f60",
    email: str = "sv@husc.edu.vn",
    full_name: str = "Nguyen Van A",
    role: Role = Role.STUDENT,
    status: UserStatus = UserStatus.ACTIVE,
) -> User:
    now = datetime.now(UTC)
    return User(
        id=user_id,
        role=role,
        email=email,
        password_hash="existing-hash",
        full_name=full_name,
        status=status,
        created_at=now,
        updated_at=now,
    )


def _update_user(users: UserRepository) -> UpdateUserUseCase:
    return UpdateUserUseCase(users, can_change_role=lambda _id, _role: True)


def test_updates_only_provided_fields() -> None:
    target = _user()
    admin = _user(user_id="1a2b3c4d-5e6f-4a1b-8c2d-3e4f5a6b7c8d", role=Role.ADMIN)
    users = _StubUserRepository([target, admin])

    result = _update_user(users).execute(
        admin, UpdateUserRequest(user_id=target.id, full_name="Tran Thi B")
    )

    updated = expect_ok(result)
    assert updated.full_name == "Tran Thi B"
    assert updated.email == "sv@husc.edu.vn"
    assert updated.role is Role.STUDENT
    assert updated.status is UserStatus.ACTIVE


def test_updates_role_and_status_for_another_user() -> None:
    target = _user()
    admin = _user(user_id="1a2b3c4d-5e6f-4a1b-8c2d-3e4f5a6b7c8d", role=Role.ADMIN)
    users = _StubUserRepository([target, admin])

    result = _update_user(users).execute(
        admin,
        UpdateUserRequest(
            user_id=target.id, role=Role.LECTURER, status=UserStatus.LOCKED
        ),
    )

    updated = expect_ok(result)
    assert updated.role is Role.LECTURER
    assert updated.status is UserStatus.LOCKED


def test_rejects_email_taken_by_another_user() -> None:
    target = _user()
    other = _user(
        user_id="1a2b3c4d-5e6f-4a1b-8c2d-3e4f5a6b7c8d", email="gv@husc.edu.vn"
    )
    admin = _user(user_id="2b3c4d5e-6f7a-4b2c-9d3e-4f5a6b7c8d9e", role=Role.ADMIN)
    users = _StubUserRepository([target, other, admin])

    result = _update_user(users).execute(
        admin, UpdateUserRequest(user_id=target.id, email="gv@husc.edu.vn")
    )

    error = expect_err(result)
    assert isinstance(error, EmailAlreadyExists)
    assert users.get_user_by_id(target.id) is target
    assert target.email == "sv@husc.edu.vn"


def test_allows_unchanged_email_regardless_of_case() -> None:
    target = _user()
    admin = _user(user_id="1a2b3c4d-5e6f-4a1b-8c2d-3e4f5a6b7c8d", role=Role.ADMIN)
    users = _StubUserRepository([target, admin])

    result = _update_user(users).execute(
        admin, UpdateUserRequest(user_id=target.id, email="SV@HUSC.EDU.VN")
    )

    updated = expect_ok(result)
    assert updated.email == "SV@HUSC.EDU.VN"


def test_returns_not_found_for_unknown_user() -> None:
    admin = _user(user_id="1a2b3c4d-5e6f-4a1b-8c2d-3e4f5a6b7c8d", role=Role.ADMIN)
    users = _StubUserRepository([admin])

    result = _update_user(users).execute(
        admin,
        UpdateUserRequest(
            user_id="99999999-9999-4999-8999-999999999999", full_name="Someone"
        ),
    )

    error = expect_err(result)
    assert isinstance(error, UserNotFound)


def test_blocks_self_role_change() -> None:
    admin = _user(
        user_id="1a2b3c4d-5e6f-4a1b-8c2d-3e4f5a6b7c8d",
        role=Role.ADMIN,
        email="admin@husc.edu.vn",
    )
    users = _StubUserRepository([admin])

    result = _update_user(users).execute(
        admin, UpdateUserRequest(user_id=admin.id, role=Role.STUDENT)
    )

    error = expect_err(result)
    assert isinstance(error, SelfUpdateForbidden)
    assert admin.role is Role.ADMIN


def test_blocks_self_status_change() -> None:
    admin = _user(
        user_id="1a2b3c4d-5e6f-4a1b-8c2d-3e4f5a6b7c8d",
        role=Role.ADMIN,
        email="admin@husc.edu.vn",
    )
    users = _StubUserRepository([admin])

    result = _update_user(users).execute(
        admin, UpdateUserRequest(user_id=admin.id, status=UserStatus.LOCKED)
    )

    error = expect_err(result)
    assert isinstance(error, SelfUpdateForbidden)
    assert admin.status is UserStatus.ACTIVE


def test_allows_self_profile_update() -> None:
    admin = _user(
        user_id="1a2b3c4d-5e6f-4a1b-8c2d-3e4f5a6b7c8d",
        role=Role.ADMIN,
        email="admin@husc.edu.vn",
    )
    users = _StubUserRepository([admin])

    result = _update_user(users).execute(
        admin, UpdateUserRequest(user_id=admin.id, full_name="Quản trị viên")
    )

    updated = expect_ok(result)
    assert updated.full_name == "Quản trị viên"
