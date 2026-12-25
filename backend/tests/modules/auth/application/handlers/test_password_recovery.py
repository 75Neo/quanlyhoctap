from dataclasses import dataclass, replace
from datetime import UTC, datetime
from unittest.mock import Mock

import pytest
from returns.result import Failure, Success

from app.modules.auth.application.commands.recovery.complete_password_recovery import (
    CompletePasswordRecovery,
    CompletePasswordRecoveryHandler,
)
from app.modules.auth.application.commands.recovery.issue_recovery_link import (
    IssueRecoveryLink,
    IssueRecoveryLinkHandler,
)
from app.modules.auth.application.commands.recovery.mark_recovery_link_sent import (
    MarkRecoveryLinkSent,
    MarkRecoveryLinkSentHandler,
)
from app.modules.auth.application.commands.recovery.reject_recovery_request import (
    RejectRecoveryRequest,
    RejectRecoveryRequestHandler,
)
from app.modules.auth.application.commands.recovery.request_password_recovery import (
    RequestPasswordRecovery,
    RequestPasswordRecoveryHandler,
)
from app.modules.auth.application.errors import (
    AuthenticationUnavailable,
    InvalidRecoveryToken,
    PasswordRecoveryConflict,
    PasswordUpdateConflict,
    PermissionDenied,
)
from app.modules.auth.application.ports import (
    RecoveryStore,
    RecoveryStoreUnavailable,
    RecoveryTicket,
)
from app.modules.auth.application.queries.recovery.list_recovery_requests import (
    ListRecoveryRequests,
    ListRecoveryRequestsHandler,
)
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.types import Role, UserStatus
from tests.helpers import expect_err, expect_ok

NOW = datetime(2026, 10, 1, tzinfo=UTC)


@dataclass
class RecoveryHarness:
    """Runs each recovery handler against the same mocked collaborators."""

    users: Mock
    sessions: Mock
    passwords: Mock
    store: Mock

    def request(self, email: str, client_ip: str):
        return RequestPasswordRecoveryHandler(self.users, self.store).handle(
            RequestPasswordRecovery(email, client_ip)
        )

    def list_page(self, actor: User, page: int, limit: int, status: str | None):
        return ListRecoveryRequestsHandler(self.store).handle(
            ListRecoveryRequests(actor, page, limit, status)
        )

    def issue(self, actor: User, request_id: str):
        return IssueRecoveryLinkHandler(self.users, self.store).handle(
            IssueRecoveryLink(actor, request_id)
        )

    def reject(self, actor: User, request_id: str):
        return RejectRecoveryRequestHandler(self.store).handle(
            RejectRecoveryRequest(actor, request_id)
        )

    def mark_sent(self, actor: User, request_id: str):
        return MarkRecoveryLinkSentHandler(self.store).handle(
            MarkRecoveryLinkSent(actor, request_id)
        )

    def complete(self, token: str, new_password: str):
        return CompletePasswordRecoveryHandler(
            self.users, self.sessions, self.passwords, self.store
        ).handle(CompletePasswordRecovery(token, new_password))


def user(role: Role = Role.STUDENT) -> User:
    return User(
        "u1", role, "student@school.edu", "old", "Student", UserStatus.ACTIVE, NOW, NOW
    )


def ticket() -> RecoveryTicket:
    return RecoveryTicket("request-1", "u1", "student@school.edu", NOW, "PENDING")


@pytest.fixture
def service():
    users, sessions, passwords, store = Mock(), Mock(), Mock(), Mock(spec=RecoveryStore)
    users.get_user_by_email.return_value = user()
    users.get_user_by_id.return_value = user()
    users.reset_password.return_value = True
    sessions.revoke_all.return_value = Success(None)
    passwords.hash.return_value = Success("new-hash")
    store.allow_request.return_value = True
    store.get.return_value = ticket()
    store.issue.return_value = "token"
    store.has_live_token.return_value = True
    store.consume.return_value = ticket()
    store.reject.return_value = True
    store.mark_sent.return_value = True
    return RecoveryHarness(users, sessions, passwords, store)


@pytest.mark.parametrize("existing", [None, "locked"])
def test_forgot_password_does_not_reveal_account_existence(service, existing):
    service.users.get_user_by_email.return_value = (
        None if existing is None else replace(user(), status=UserStatus.LOCKED)
    )
    assert expect_ok(service.request("student@school.edu", "127.0.0.1")) is None
    service.store.create.assert_not_called()


def test_known_active_user_creates_request(service):
    assert expect_ok(service.request("student@school.edu", "127.0.0.1")) is None
    service.store.create.assert_called_once_with("u1", "student@school.edu")


def test_throttled_request_does_not_read_user(service):
    service.store.allow_request.return_value = False
    assert expect_ok(service.request("someone@school.edu", "127.0.0.1")) is None
    service.users.get_user_by_email.assert_not_called()


def test_recovery_queue_requires_admin(service):
    assert expect_err(service.list_page(user(), 1, 10, None)) == PermissionDenied()
    assert expect_err(service.issue(user(), "request-1")) == PermissionDenied()
    assert expect_err(service.reject(user(), "request-1")) == PermissionDenied()
    assert expect_err(service.mark_sent(user(), "request-1")) == PermissionDenied()
    service.store.get.assert_not_called()


def test_admin_can_issue_once_for_matching_active_account(service):
    result = expect_ok(service.issue(user(Role.ADMIN), "request-1"))
    assert result[1] == "token"
    service.store.issue.assert_called_once_with("request-1", "u1")


def test_admin_cannot_issue_for_changed_email(service):
    service.users.get_user_by_id.return_value = replace(user(), email="new@school.edu")
    assert (
        expect_err(service.issue(user(Role.ADMIN), "request-1"))
        == PasswordRecoveryConflict()
    )
    service.store.issue.assert_not_called()


def test_invalid_token_is_rejected_before_hashing(service):
    service.store.has_live_token.return_value = False
    assert expect_err(service.complete("bad", "pass")) == InvalidRecoveryToken()
    service.passwords.hash.assert_not_called()


def test_failed_hash_does_not_consume_token(service):
    service.passwords.hash.return_value = Failure(AuthenticationUnavailable())
    assert expect_err(service.complete("token", "pass")) == AuthenticationUnavailable()
    service.store.consume.assert_not_called()


def test_recovery_requires_single_use_token(service):
    service.store.consume.return_value = None
    assert expect_err(service.complete("token", "pass")) == InvalidRecoveryToken()
    service.users.reset_password.assert_not_called()


def test_recovery_changes_password_and_revokes_sessions(service):
    assert expect_ok(service.complete("token", "fresh-password")) is None
    service.users.reset_password.assert_called_once_with("u1", "old", "new-hash")
    service.sessions.revoke_all.assert_called_once_with("u1")
    service.store.complete.assert_called_once_with("request-1")


def test_concurrent_password_change_blocks_recovery(service):
    service.users.reset_password.return_value = False
    assert expect_err(service.complete("token", "pass")) == PasswordUpdateConflict()
    service.sessions.revoke_all.assert_not_called()


def test_recovery_store_outage_maps_to_unavailable(service):
    service.store.allow_request.side_effect = RecoveryStoreUnavailable()
    assert (
        expect_err(service.request("student@school.edu", "127.0.0.1"))
        == AuthenticationUnavailable()
    )
