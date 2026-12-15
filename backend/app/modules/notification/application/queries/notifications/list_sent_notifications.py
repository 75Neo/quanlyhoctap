"""List notifications the actor has sent."""

from dataclasses import dataclass

from app.modules.notification.domain.models import (
    Notification,
    NotificationStatus,
)
from app.modules.notification.domain.repositories import NotificationRepository
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListSentNotifications:
    actor_id: str
    page: int
    limit: int
    search: str | None = None
    status: NotificationStatus | None = None


class ListSentNotificationsHandler:
    def __init__(self, repository: NotificationRepository) -> None:
        self.repository = repository

    def handle(self, query: ListSentNotifications) -> Page[Notification]:
        items, total = self.repository.sent(
            query.actor_id,
            query.page,
            query.limit,
            search=query.search,
            status=query.status,
        )
        return Page(items=items, total=total)
