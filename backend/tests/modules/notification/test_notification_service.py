from dataclasses import replace
from datetime import UTC, datetime
from unittest.mock import Mock

import pytest

from app.modules.auth.domain.types import Role
from app.modules.notification.application.service import (
    NotificationConflict,
    NotificationForbidden,
    NotificationInvalid,
    NotificationNotFound,
    NotificationService,
)
from app.modules.notification.domain.models import (
    InboxItem,
    Notification,
    NotificationStatus,
    NotificationType,
)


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


@pytest.fixture
def service() -> NotificationService:
    repo = Mock()
    audience = Mock()
    audience.lecturer_teaches.return_value = True
    audience.recipients.return_value = ["student"]
    repo.get.return_value = notification()
    repo.publish.return_value = notification(status=NotificationStatus.PUBLISHED)
    return NotificationService(repo, audience)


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
    with pytest.raises(NotificationForbidden):
        service.create("lecturer", role, kind, "Title", "Text", class_id)
    service.repository.create.assert_not_called()


def test_class_notice_requires_assigned_lecturer(service):
    service.audience.lecturer_teaches.return_value = False
    with pytest.raises(NotificationForbidden):
        service.create(
            "lecturer", Role.LECTURER, NotificationType.CLASS, "T", "C", "class"
        )


def test_eligible_sender_can_create(service):
    service.create("lecturer", Role.LECTURER, NotificationType.CLASS, "T", "C", "class")
    service.repository.create.assert_called_once_with(
        "lecturer", NotificationType.CLASS, "T", "C", "class"
    )


def test_other_sender_cannot_edit_or_archive(service):
    with pytest.raises(NotificationNotFound):
        service.update("notice", "intruder", "changed", None)
    with pytest.raises(NotificationNotFound):
        service.archive("notice", "intruder")
    service.repository.update.assert_not_called()
    service.repository.archive.assert_not_called()


def test_only_drafts_can_be_edited_or_published(service):
    service.repository.get.return_value = notification(
        status=NotificationStatus.PUBLISHED
    )
    with pytest.raises(NotificationConflict):
        service.update("notice", "lecturer", "changed", None)
    with pytest.raises(NotificationConflict):
        service.publish("notice", "lecturer", Role.LECTURER, None)


def test_class_recipients_cannot_be_chosen_manually(service):
    with pytest.raises(NotificationInvalid):
        service.publish("notice", "lecturer", Role.LECTURER, ["other"])
    service.audience.recipients.assert_not_called()


def test_publish_requires_recipients(service):
    service.audience.recipients.return_value = []
    with pytest.raises(NotificationInvalid):
        service.publish("notice", "lecturer", Role.LECTURER, None)
    service.repository.publish.assert_not_called()


def test_publish_resolves_class_audience(service):
    service.publish("notice", "lecturer", Role.LECTURER, None)
    service.audience.recipients.assert_called_once_with(
        NotificationType.CLASS, "class", "lecturer", None
    )
    service.repository.publish.assert_called_once_with(
        "notice", "lecturer", ["student"]
    )


def test_only_sender_or_recipient_can_read(service):
    assert service.detail("notice", "lecturer").notification.id == "notice"
    service.repository.received.return_value = InboxItem(notification(), None)
    assert service.detail("notice", "student").notification.id == "notice"
    service.repository.received.return_value = None
    with pytest.raises(NotificationNotFound):
        service.detail("notice", "intruder")


def test_only_recipient_can_mark_read(service):
    service.repository.mark_read.return_value = None
    with pytest.raises(NotificationNotFound):
        service.mark_read("notice", "intruder")
