"""Mark a received notification as read."""

from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.notification.application.errors import (
    NotificationError,
    NotificationNotFound,
)
from app.modules.notification.domain.models import (
    InboxItem,
)
from app.modules.notification.domain.repositories import NotificationRepository


@dataclass(frozen=True, slots=True)
class MarkNotificationRead:
    id: str
    actor_id: str


class MarkNotificationReadHandler:
    def __init__(self, repository: NotificationRepository) -> None:
        self.repository = repository

    def handle(
        self, command: MarkNotificationRead
    ) -> Result[InboxItem, NotificationError]:
        result = self.repository.mark_read(command.id, command.actor_id)
        if result is None:
            return Failure(NotificationNotFound())
        return Success(result)
