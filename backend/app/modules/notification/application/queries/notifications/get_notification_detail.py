"""Read a notification the actor sent or received."""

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
class GetNotificationDetail:
    id: str
    actor_id: str


class GetNotificationDetailHandler:
    def __init__(self, repository: NotificationRepository) -> None:
        self.repository = repository

    def handle(
        self, query: GetNotificationDetail
    ) -> Result[InboxItem, NotificationError]:
        item = self.repository.get(query.id)
        if item is not None and item.sender_id == query.actor_id:
            return Success(InboxItem(item, None))
        received = self.repository.received(query.id, query.actor_id)
        if received is None:
            return Failure(NotificationNotFound())
        return Success(received)
