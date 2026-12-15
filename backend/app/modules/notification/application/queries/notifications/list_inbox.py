"""List the actor's received notifications."""

from dataclasses import dataclass

from app.modules.notification.domain.models import (
    InboxItem,
    NotificationType,
)
from app.modules.notification.domain.repositories import NotificationRepository
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListInbox:
    actor_id: str
    page: int
    limit: int
    unread_only: bool
    search: str | None = None
    type: NotificationType | None = None


class ListInboxHandler:
    def __init__(self, repository: NotificationRepository) -> None:
        self.repository = repository

    def handle(self, query: ListInbox) -> Page[InboxItem]:
        items, total = self.repository.inbox(
            query.actor_id,
            query.page,
            query.limit,
            query.unread_only,
            search=query.search,
            type=query.type,
        )
        return Page(items=items, total=total)
