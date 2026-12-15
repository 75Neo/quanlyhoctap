"""Write and read access to notifications, implemented by infrastructure."""

from collections.abc import Sequence
from typing import Protocol

from app.modules.notification.domain.models import (
    InboxItem,
    Notification,
    NotificationStatus,
    NotificationType,
)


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
        self,
        sender_id: str,
        page: int,
        limit: int,
        *,
        search: str | None = None,
        status: NotificationStatus | None = None,
    ) -> tuple[list[Notification], int]: ...
    def inbox(
        self,
        user_id: str,
        page: int,
        limit: int,
        unread_only: bool,
        *,
        search: str | None = None,
        type: NotificationType | None = None,
    ) -> tuple[list[InboxItem], int]: ...
    def mark_read(self, id: str, user_id: str) -> InboxItem | None: ...
    def received(self, id: str, user_id: str) -> InboxItem | None: ...
    def unread_count(self, user_id: str) -> int: ...
