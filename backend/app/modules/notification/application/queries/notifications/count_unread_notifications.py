"""Count the actor's unread notifications."""

from dataclasses import dataclass

from app.modules.notification.domain.repositories import NotificationRepository


@dataclass(frozen=True, slots=True)
class CountUnreadNotifications:
    actor_id: str


class CountUnreadNotificationsHandler:
    def __init__(self, repository: NotificationRepository) -> None:
        self.repository = repository

    def handle(self, query: CountUnreadNotifications) -> int:
        return self.repository.unread_count(query.actor_id)
