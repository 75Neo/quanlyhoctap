"""Edit the title or content of the sender's own draft."""

from dataclasses import dataclass

from returns.pipeline import is_successful
from returns.result import Failure, Result, Success

from app.modules.notification.application.errors import (
    NotificationConflict,
    NotificationError,
    NotificationRejected,
)
from app.modules.notification.application.policies import find_owned
from app.modules.notification.domain.models import (
    Notification,
    NotificationStatus,
)
from app.modules.notification.domain.repositories import NotificationRepository


@dataclass(frozen=True, slots=True)
class UpdateNotification:
    id: str
    actor_id: str
    title: str | None
    content: str | None


class UpdateNotificationHandler:
    def __init__(self, repository: NotificationRepository) -> None:
        self.repository = repository

    def handle(
        self, command: UpdateNotification
    ) -> Result[Notification, NotificationError]:
        owned = find_owned(self.repository, command.id, command.actor_id)
        if not is_successful(owned):
            return Failure(owned.failure())
        if owned.unwrap().status is not NotificationStatus.DRAFT:
            return Failure(NotificationConflict("Only drafts can be edited"))
        try:
            return Success(
                self.repository.update(
                    command.id, command.actor_id, command.title, command.content
                )
            )
        except NotificationRejected as rejected:
            return Failure(rejected.error)
