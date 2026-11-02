"""Ports the notification handlers need from infrastructure."""

from collections.abc import Sequence
from typing import Protocol

from app.modules.notification.domain.models import NotificationType


class NotificationAudience(Protocol):
    def lecturer_teaches(self, lecturer_id: str, class_id: str) -> bool: ...
    def recipients(
        self,
        type: NotificationType,
        class_id: str | None,
        sender_id: str,
        selected: Sequence[str] | None,
    ) -> list[str]: ...
