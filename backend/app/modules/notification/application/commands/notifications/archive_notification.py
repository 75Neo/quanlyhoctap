"""Archive one of the sender's notifications."""

from dataclasses import dataclass

from returns.pipeline import is_successful
from returns.result import Failure, Result, Success

from app.modules.notification.application.errors import (
    NotificationError,
    NotificationRejected,
)
from app.modules.notification.application.policies import find_owned
from app.modules.notification.domain.repositories import NotificationRepository


@dataclass(frozen=True, slots=True)
class ArchiveNotification:
    id: str
    actor_id: str


class ArchiveNotificationHandler:
    def __init__(self, repository: NotificationRepository) -> None:
        self.repository = repository

    def handle(self, command: ArchiveNotification) -> Result[None, NotificationError]:
        owned = find_owned(self.repository, command.id, command.actor_id)
        if not is_successful(owned):
            return Failure(owned.failure())
        try:
            self.repository.archive(command.id, command.actor_id)
        except NotificationRejected as rejected:
            return Failure(rejected.error)
        return Success(None)
