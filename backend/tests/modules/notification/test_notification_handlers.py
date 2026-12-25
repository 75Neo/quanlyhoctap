from dataclasses import dataclass, replace
from datetime import UTC, datetime
from unittest.mock import Mock

import pytest

from app.modules.auth.domain.types import Role
from app.modules.notification.application.commands.notifications import (
    ArchiveNotification,
    ArchiveNotificationHandler,
    CreateNotification,
    CreateNotificationHandler,
    MarkNotificationRead,
    MarkNotificationReadHandler,
    PublishNotification,
    PublishNotificationHandler,
    UpdateNotification,
    UpdateNotificationHandler,
)
from app.modules.notification.application.errors import (
    NotificationConflict,
    NotificationForbidden,
    NotificationInvalid,
    NotificationNotFound,
)
from app.modules.notification.application.queries.notifications import (
    GetNotificationDetail,
    GetNotificationDetailHandler,
)
from app.modules.notification.domain.models import (
    InboxItem,
    Notification,
    NotificationStatus,
    NotificationType,
)
from tests.helpers import expect_err, expect_ok


def notification(**changes: object) -> Notification:
    now = datetime.now(UTC)
    item = Notification(
        id="notice",
        sender_id="lecturer",
        course_class_id="class",
        type=NotificationType.CLASS,
        title="Title",
        content="Content",
        status=NotificationStatus.DRAFT,
        published_at=None,
        created_at=now,
        updated_at=now,
    )
    return replace(item, **changes)


@dataclass
class NotificationHarness:
    """Runs each notification handler against the same mocked collaborators."""

    repository: Mock
    audience: Mock

    def create(self, actor_id, role, type, title, content, course_class_id):
        return CreateNotificationHandler(self.repository, self.audience).handle(
            CreateNotification(actor_id, role, type, title, content, course_class_id)
        )

    def update(self, id, actor_id, title, content):
        return UpdateNotificationHandler(self.repository).handle(
            UpdateNotification(id, actor_id, title, content)
        )

    def publish(self, id, actor_id, role, recipient_ids):
        return PublishNotificationHandler(self.repository, self.audience).handle(
            PublishNotification(id, actor_id, role, recipient_ids)
        )

    def archive(self, id, actor_id):
        return ArchiveNotificationHandler(self.repository).handle(
            ArchiveNotification(id, actor_id)
        )

    def mark_read(self, id, actor_id):
        return MarkNotificationReadHandler(self.repository).handle(
            MarkNotificationRead(id, actor_id)
        )

    def detail(self, id, actor_id):
        return GetNotificationDetailHandler(self.repository).handle(
            GetNotificationDetail(id, actor_id)
        )


@pytest.fixture
def service() -> NotificationHarness:
    repo = Mock()
    audience = Mock()
    audience.lecturer_teaches.return_value = True
    audience.recipients.return_value = ["student"]
    repo.get.return_value = notification()
    repo.publish.return_value = notification(status=NotificationStatus.PUBLISHED)
    return NotificationHarness(repo, audience)


@pytest.mark.parametrize(
    ("role", "kind", "class_id"),
    [
        (Role.STUDENT, NotificationType.CLASS, "class"),
        (Role.LECTURER, NotificationType.ACADEMIC, None),
        (Role.ADMIN, NotificationType.ACADEMIC, None),
        (Role.STUDENT, NotificationType.GENERAL, None),
    ],
)
def test_sender_permissions(service, role, kind, class_id):
    assert isinstance(
        expect_err(service.create("lecturer", role, kind, "Title", "Text", class_id)),
        NotificationForbidden,
    )
    service.repository.create.assert_not_called()


def test_class_notice_requires_assigned_lecturer(service):
    service.audience.lecturer_teaches.return_value = False
    assert isinstance(
        expect_err(
            service.create(
                "lecturer", Role.LECTURER, NotificationType.CLASS, "T", "C", "class"
            )
        ),
        NotificationForbidden,
    )


def test_eligible_sender_can_create(service):
    expect_ok(
        service.create(
            "lecturer", Role.LECTURER, NotificationType.CLASS, "T", "C", "class"
        )
    )
    service.repository.create.assert_called_once_with(
        "lecturer", NotificationType.CLASS, "T", "C", "class"
    )


def test_other_sender_cannot_edit_or_archive(service):
    assert isinstance(
        expect_err(service.update("notice", "intruder", "changed", None)),
        NotificationNotFound,
    )
    assert isinstance(
        expect_err(service.archive("notice", "intruder")), NotificationNotFound
    )
    service.repository.update.assert_not_called()
    service.repository.archive.assert_not_called()


def test_only_drafts_can_be_edited_or_published(service):
    service.repository.get.return_value = notification(
        status=NotificationStatus.PUBLISHED
    )
    assert isinstance(
        expect_err(service.update("notice", "lecturer", "changed", None)),
        NotificationConflict,
    )
    assert isinstance(
        expect_err(service.publish("notice", "lecturer", Role.LECTURER, None)),
        NotificationConflict,
    )


def test_class_recipients_cannot_be_chosen_manually(service):
    assert isinstance(
        expect_err(service.publish("notice", "lecturer", Role.LECTURER, ["other"])),
        NotificationInvalid,
    )
    service.audience.recipients.assert_not_called()


def test_publish_requires_recipients(service):
    service.audience.recipients.return_value = []
    assert isinstance(
        expect_err(service.publish("notice", "lecturer", Role.LECTURER, None)),
        NotificationInvalid,
    )
    service.repository.publish.assert_not_called()


def test_publish_resolves_class_audience(service):
    expect_ok(service.publish("notice", "lecturer", Role.LECTURER, None))
    service.audience.recipients.assert_called_once_with(
        NotificationType.CLASS, "class", "lecturer", None
    )
    service.repository.publish.assert_called_once_with(
        "notice", "lecturer", ["student"]
    )


def test_only_sender_or_recipient_can_read(service):
    assert expect_ok(service.detail("notice", "lecturer")).notification.id == "notice"
    service.repository.received.return_value = InboxItem(notification(), None)
    assert expect_ok(service.detail("notice", "student")).notification.id == "notice"
    service.repository.received.return_value = None
    assert isinstance(
        expect_err(service.detail("notice", "intruder")), NotificationNotFound
    )


def test_only_recipient_can_mark_read(service):
    service.repository.mark_read.return_value = None
    assert isinstance(
        expect_err(service.mark_read("notice", "intruder")), NotificationNotFound
    )
