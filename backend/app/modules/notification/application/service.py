"""Notification policies and workflows, independent of HTTP and SQLModel."""

from collections.abc import Sequence
from typing import Protocol

from app.modules.auth.domain.types import Role
from app.modules.notification.domain.models import (
    InboxItem,
    Notification,
    NotificationStatus,
    NotificationType,
)


class NotificationError(Exception):
    pass


class NotificationNotFound(NotificationError):
    pass


class NotificationForbidden(NotificationError):
    pass


class NotificationConflict(NotificationError):
    pass


class NotificationInvalid(NotificationError):
    pass


class NotificationRepository(Protocol):
    def create(
        self,
        sender_id: str,
        type: NotificationType,
        title: str,
        content: str,
        course_class_id: str | None,
    ) -> Notification: ...
    def get(self, id: str) -> Notification | None: ...
    def update(
        self, id: str, sender_id: str, title: str | None, content: str | None
    ) -> Notification: ...
    def publish(
        self, id: str, sender_id: str, recipients: Sequence[str]
    ) -> Notification: ...
    def archive(self, id: str, sender_id: str) -> None: ...
    def sent(
        self, sender_id: str, page: int, limit: int
    ) -> tuple[list[Notification], int]: ...
    def inbox(
        self, user_id: str, page: int, limit: int, unread_only: bool
    ) -> tuple[list[InboxItem], int]: ...
    def mark_read(self, id: str, user_id: str) -> InboxItem | None: ...
    def received(self, id: str, user_id: str) -> InboxItem | None: ...
    def unread_count(self, user_id: str) -> int: ...


class NotificationAudience(Protocol):
    def lecturer_teaches(self, lecturer_id: str, class_id: str) -> bool: ...
    def recipients(
        self,
        type: NotificationType,
        class_id: str | None,
        sender_id: str,
        selected: Sequence[str] | None,
    ) -> list[str]: ...


class NotificationService:
    def __init__(
        self, repository: NotificationRepository, audience: NotificationAudience
    ):
        self.repository = repository
        self.audience = audience

    def _authorize_sender(
        self,
        actor_id: str,
        role: Role,
        type: NotificationType,
        class_id: str | None,
    ) -> None:
        if type is NotificationType.CLASS:
            if (
                role is not Role.LECTURER
                or class_id is None
                or not self.audience.lecturer_teaches(actor_id, class_id)
            ):
                raise NotificationForbidden(
                    "Only an assigned lecturer can notify a class"
                )
        elif class_id is not None:
            raise NotificationInvalid("Only CLASS notifications can specify a class")
        elif type is NotificationType.ACADEMIC and role is not Role.ACADEMIC_AFFAIRS:
            raise NotificationForbidden("Academic affairs role required")
        elif type is NotificationType.GENERAL and role not in (
            Role.ADMIN,
            Role.ACADEMIC_AFFAIRS,
        ):
            raise NotificationForbidden("Admin or academic affairs role required")

    def create(
        self,
        actor_id: str,
        role: Role,
        type: NotificationType,
        title: str,
        content: str,
        course_class_id: str | None,
    ) -> Notification:
        self._authorize_sender(actor_id, role, type, course_class_id)
        return self.repository.create(actor_id, type, title, content, course_class_id)

    def _owned(self, id: str, actor_id: str) -> Notification:
        item = self.repository.get(id)
        if item is None or item.sender_id != actor_id:
            raise NotificationNotFound("Notification not found")
        return item

    def update(
        self, id: str, actor_id: str, title: str | None, content: str | None
    ) -> Notification:
        item = self._owned(id, actor_id)
        if item.status is not NotificationStatus.DRAFT:
            raise NotificationConflict("Only drafts can be edited")
        return self.repository.update(id, actor_id, title, content)

    def publish(
        self,
        id: str,
        actor_id: str,
        role: Role,
        selected: Sequence[str] | None,
    ) -> Notification:
        item = self._owned(id, actor_id)
        if item.status is not NotificationStatus.DRAFT:
            raise NotificationConflict("Only drafts can be published")
        self._authorize_sender(actor_id, role, item.type, item.course_class_id)
        if item.type is NotificationType.CLASS and selected is not None:
            raise NotificationInvalid("Class recipients are derived from enrollments")
        recipients = self.audience.recipients(
            item.type, item.course_class_id, actor_id, selected
        )
        if not recipients:
            raise NotificationInvalid("No eligible recipients")
        return self.repository.publish(id, actor_id, recipients)

    def archive(self, id: str, actor_id: str) -> None:
        self._owned(id, actor_id)
        self.repository.archive(id, actor_id)

    def sent(
        self, actor_id: str, page: int, limit: int
    ) -> tuple[list[Notification], int]:
        return self.repository.sent(actor_id, page, limit)

    def inbox(
        self, actor_id: str, page: int, limit: int, unread_only: bool
    ) -> tuple[list[InboxItem], int]:
        return self.repository.inbox(actor_id, page, limit, unread_only)

    def mark_read(self, id: str, actor_id: str) -> InboxItem:
        result = self.repository.mark_read(id, actor_id)
        if result is None:
            raise NotificationNotFound("Notification not found")
        return result

    def detail(self, id: str, actor_id: str) -> InboxItem:
        item = self.repository.get(id)
        if item is not None and item.sender_id == actor_id:
            return InboxItem(item, None)
        received = self.repository.received(id, actor_id)
        if received is None:
            raise NotificationNotFound("Notification not found")
        return received

    def unread_count(self, actor_id: str) -> int:
        return self.repository.unread_count(actor_id)
