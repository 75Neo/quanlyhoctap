"""Authentication use cases with mocked persistence, hashing, and session storage."""

from dataclasses import replace
from datetime import UTC, datetime
from unittest.mock import Mock

import pytest
from returns.pipeline import is_successful
from returns.result import Failure, Result, Success

from app.core.sessions import AuthSession, credential_fingerprint, token_hash
from app.modules.auth.application.commands.sessions.login import Login, LoginHandler
from app.modules.auth.application.commands.sessions.logout import Logout, LogoutHandler
from app.modules.auth.application.commands.users.change_password import (
    ChangePassword,
    ChangePasswordHandler,
)
from app.modules.auth.application.commands.users.reset_user_password import (
    ResetUserPassword,
    ResetUserPasswordHandler,
)
from app.modules.auth.application.errors import (
    AuthenticationUnavailable,
    InvalidCredentials,
    InvalidSession,
    PasswordUpdateConflict,
    PermissionDenied,
    UserNotFound,
)
from app.modules.auth.application.ports import PasswordService, SessionStore
from app.modules.auth.application.queries.sessions.authenticate import (
    Authenticate,
    AuthenticateHandler,
)
from app.modules.auth.application.queries.sessions.authorize_roles import (
    AuthorizeRoles,
    AuthorizeRolesHandler,
)
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.repositories import UserRepository
from app.modules.auth.domain.types import Role, UserStatus
from tests.helpers import expect_err, expect_ok

TOKEN = "A" * 43
USER_ID = "11111111-1111-4111-8111-111111111111"
NOW = datetime(2026, 10, 1, tzinfo=UTC)


@pytest.fixture
def user() -> User:
    return User(
        USER_ID,
        Role.STUDENT,
        "student@example.com",
        "stored-hash",
        "Student",
        UserStatus.ACTIVE,
        NOW,
        NOW,
    )


@pytest.fixture
def users(user: User) -> Mock:
    repo = Mock(spec=UserRepository)
    repo.get_user_by_email.return_value = user
    repo.get_user_by_id.return_value = user
    repo.replace_password.return_value = True
    repo.reset_password.return_value = True
    return repo


@pytest.fixture
def passwords() -> Mock:
    service = Mock(spec=PasswordService)
    service.verify.return_value = True
    service.hash.return_value = Success("new-hash")
    return service


@pytest.fixture
def sessions(user: User) -> Mock:
    store = Mock(spec=SessionStore)
    store.get_version.return_value = Success(7)
    store.create.return_value = Success(True)
    store.get.return_value = Success(
        AuthSession(user.id, credential_fingerprint(user.password_hash), 7)
    )
    store.delete.return_value = Success(None)
    store.revoke_all.return_value = Success(None)
    return store


def test_login_creates_session_with_current_password_fingerprint(
    user: User, users: Mock, passwords: Mock, sessions: Mock
) -> None:
    login = expect_ok(
        LoginHandler(users, sessions, passwords, 3600).handle(
            Login(user.email, "correct-password")
        )
    )

    assert login.expires_in == 3600
    hashed_token, created_session, ttl = sessions.create.call_args.args
    assert hashed_token == expect_ok(token_hash(login.access_token))
    assert created_session == AuthSession(
        user.id, credential_fingerprint(user.password_hash), 7
    )
    assert ttl == 3600
    passwords.verify.assert_called_once_with("correct-password", user.password_hash)


def test_login_verifies_missing_user_without_creating_session(
    users: Mock, passwords: Mock, sessions: Mock
) -> None:
    users.get_user_by_email.return_value = None
    passwords.verify.return_value = False

    error = expect_err(
        LoginHandler(users, sessions, passwords, 3600).handle(
            Login("unknown@example.com", "password")
        )
    )

    assert error == InvalidCredentials()
    passwords.verify.assert_called_once_with("password", None)
    sessions.get_version.assert_not_called()


@pytest.mark.parametrize("invalid", ["password", "status"])
def test_login_rejects_invalid_credentials_without_session(
    user: User, users: Mock, passwords: Mock, sessions: Mock, invalid: str
) -> None:
    if invalid == "password":
        passwords.verify.return_value = False
    else:
        users.get_user_by_email.return_value = replace(user, status=UserStatus.DISABLED)

    assert (
        expect_err(
            LoginHandler(users, sessions, passwords, 3600).handle(
                Login(user.email, "password")
            )
        )
        == InvalidCredentials()
    )
    sessions.create.assert_not_called()


def test_login_propagates_session_version_failure(
    user: User, users: Mock, passwords: Mock, sessions: Mock
) -> None:
    sessions.get_version.return_value = Failure(AuthenticationUnavailable())

    assert (
        expect_err(
            LoginHandler(users, sessions, passwords, 3600).handle(
                Login(user.email, "password")
            )
        )
        == AuthenticationUnavailable()
    )
    sessions.create.assert_not_called()


@pytest.mark.parametrize(
    "creation", [Failure(AuthenticationUnavailable()), Success(False)]
)
def test_login_handles_session_creation_failure(
    user: User,
    users: Mock,
    passwords: Mock,
    sessions: Mock,
    creation: Result[bool, AuthenticationUnavailable],
) -> None:
    sessions.create.return_value = creation
    error = expect_err(
        LoginHandler(users, sessions, passwords, 3600).handle(
            Login(user.email, "password")
        )
    )
    assert error == (
        AuthenticationUnavailable()
        if not is_successful(creation)
        else InvalidCredentials()
    )


def test_authenticate_rejects_malformed_token_before_lookup(
    users: Mock, sessions: Mock
) -> None:
    assert expect_err(
        AuthenticateHandler(users, sessions).handle(Authenticate("invalid"))
    ) == (InvalidSession())
    sessions.get.assert_not_called()


@pytest.mark.parametrize("missing", ["session", "user"])
def test_authenticate_rejects_missing_session_or_user(
    users: Mock, sessions: Mock, missing: str
) -> None:
    if missing == "session":
        sessions.get.return_value = Success(None)
    else:
        users.get_user_by_id.return_value = None

    assert expect_err(
        AuthenticateHandler(users, sessions).handle(Authenticate(TOKEN))
    ) == (InvalidSession())


@pytest.mark.parametrize("stale", ["password", "status"])
def test_authenticate_rejects_stale_or_disabled_user(
    user: User, users: Mock, sessions: Mock, stale: str
) -> None:
    users.get_user_by_id.return_value = (
        replace(user, password_hash="changed-hash")
        if stale == "password"
        else replace(user, status=UserStatus.DISABLED)
    )

    assert expect_err(
        AuthenticateHandler(users, sessions).handle(Authenticate(TOKEN))
    ) == (InvalidSession())


def test_authenticate_returns_active_user(
    user: User, users: Mock, sessions: Mock
) -> None:
    assert (
        expect_ok(AuthenticateHandler(users, sessions).handle(Authenticate(TOKEN)))
        is user
    )
    sessions.get.assert_called_once_with(expect_ok(token_hash(TOKEN)))


def test_authenticate_propagates_store_failure(users: Mock, sessions: Mock) -> None:
    sessions.get.return_value = Failure(AuthenticationUnavailable())
    assert expect_err(
        AuthenticateHandler(users, sessions).handle(Authenticate(TOKEN))
    ) == (AuthenticationUnavailable())


@pytest.mark.parametrize("token", [None, "invalid"])
def test_logout_ignores_missing_or_malformed_token(
    sessions: Mock, token: str | None
) -> None:
    assert expect_ok(LogoutHandler(sessions).handle(Logout(token))) is None
    sessions.get.assert_not_called()


def test_logout_deletes_existing_session(user: User, sessions: Mock) -> None:
    assert expect_ok(LogoutHandler(sessions).handle(Logout(TOKEN))) is None
    sessions.delete.assert_called_once_with(expect_ok(token_hash(TOKEN)), user.id)


def test_logout_does_not_delete_missing_session(sessions: Mock) -> None:
    sessions.get.return_value = Success(None)
    assert expect_ok(LogoutHandler(sessions).handle(Logout(TOKEN))) is None
    sessions.delete.assert_not_called()


@pytest.mark.parametrize("operation", ["get", "delete"])
def test_logout_propagates_session_store_failure(
    sessions: Mock, operation: str
) -> None:
    getattr(sessions, operation).return_value = Failure(AuthenticationUnavailable())
    assert expect_err(LogoutHandler(sessions).handle(Logout(TOKEN))) == (
        AuthenticationUnavailable()
    )


def test_change_password_rejects_wrong_current_password(
    user: User, users: Mock, sessions: Mock, passwords: Mock
) -> None:
    passwords.verify.return_value = False
    assert (
        expect_err(
            ChangePasswordHandler(users, sessions, passwords).handle(
                ChangePassword(user, "wrong", "new-password")
            )
        )
        == InvalidCredentials()
    )
    users.replace_password.assert_not_called()


def test_change_password_propagates_hashing_failure(
    user: User, users: Mock, sessions: Mock, passwords: Mock
) -> None:
    passwords.hash.return_value = Failure(AuthenticationUnavailable())
    assert (
        expect_err(
            ChangePasswordHandler(users, sessions, passwords).handle(
                ChangePassword(user, "current", "new-password")
            )
        )
        == AuthenticationUnavailable()
    )
    users.replace_password.assert_not_called()


def test_change_password_rejects_compare_and_swap_conflict(
    user: User, users: Mock, sessions: Mock, passwords: Mock
) -> None:
    users.replace_password.return_value = False
    assert (
        expect_err(
            ChangePasswordHandler(users, sessions, passwords).handle(
                ChangePassword(user, "current", "new-password")
            )
        )
        == InvalidCredentials()
    )
    sessions.revoke_all.assert_not_called()


@pytest.mark.parametrize("revocation_fails", [False, True])
def test_change_password_commits_and_revokes_sessions(
    user: User, users: Mock, sessions: Mock, passwords: Mock, revocation_fails: bool
) -> None:
    if revocation_fails:
        sessions.revoke_all.return_value = Failure(AuthenticationUnavailable())
    assert (
        expect_ok(
            ChangePasswordHandler(users, sessions, passwords).handle(
                ChangePassword(user, "current", "new-password")
            )
        )
        is None
    )
    users.replace_password.assert_called_once_with(
        user.id, user.password_hash, "new-hash"
    )
    sessions.revoke_all.assert_called_once_with(user.id)


def test_reset_password_requires_admin(
    user: User, users: Mock, sessions: Mock, passwords: Mock
) -> None:
    assert (
        expect_err(
            ResetUserPasswordHandler(users, sessions, passwords).handle(
                ResetUserPassword(user, USER_ID, "new-password")
            )
        )
        == PermissionDenied()
    )
    users.get_user_by_id.assert_not_called()


def test_reset_password_checks_target_exists(
    user: User, users: Mock, sessions: Mock, passwords: Mock
) -> None:
    users.get_user_by_id.return_value = None
    assert (
        expect_err(
            ResetUserPasswordHandler(users, sessions, passwords).handle(
                ResetUserPassword(
                    replace(user, role=Role.ADMIN), USER_ID, "new-password"
                )
            )
        )
        == UserNotFound()
    )
    passwords.hash.assert_not_called()


@pytest.mark.parametrize("failure", ["hash", "compare_and_swap"])
def test_reset_password_propagates_errors_without_revocation(
    user: User, users: Mock, sessions: Mock, passwords: Mock, failure: str
) -> None:
    if failure == "hash":
        passwords.hash.return_value = Failure(AuthenticationUnavailable())
    else:
        users.reset_password.return_value = False
    assert expect_err(
        ResetUserPasswordHandler(users, sessions, passwords).handle(
            ResetUserPassword(replace(user, role=Role.ADMIN), USER_ID, "new-password")
        )
    ) == (
        AuthenticationUnavailable() if failure == "hash" else PasswordUpdateConflict()
    )
    sessions.revoke_all.assert_not_called()


@pytest.mark.parametrize("revocation_fails", [False, True])
def test_reset_password_commits_and_revokes_sessions(
    user: User, users: Mock, sessions: Mock, passwords: Mock, revocation_fails: bool
) -> None:
    if revocation_fails:
        sessions.revoke_all.return_value = Failure(AuthenticationUnavailable())
    assert (
        expect_ok(
            ResetUserPasswordHandler(users, sessions, passwords).handle(
                ResetUserPassword(
                    replace(user, role=Role.ADMIN), USER_ID, "new-password"
                )
            )
        )
        is None
    )
    users.reset_password.assert_called_once_with(
        user.id, user.password_hash, "new-hash"
    )
    sessions.revoke_all.assert_called_once_with(user.id)


def test_authorize_roles_requires_explicitly_allowed_role(user: User) -> None:
    assert (
        expect_ok(AuthorizeRolesHandler(Role.STUDENT).handle(AuthorizeRoles(user)))
        is user
    )
    assert expect_err(
        AuthorizeRolesHandler(Role.LECTURER).handle(AuthorizeRoles(user))
    ) == (PermissionDenied())
    admin = replace(user, role=Role.ADMIN)
    assert expect_err(
        AuthorizeRolesHandler(Role.STUDENT).handle(AuthorizeRoles(admin))
    ) == (PermissionDenied())
