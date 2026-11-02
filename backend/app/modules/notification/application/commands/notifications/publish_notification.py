"""Publish a draft to the recipients its type allows."""

from dataclasses import dataclass

from returns.pipeline import is_successful
from returns.result import Failure, Result, Success

from app.modules.auth.api import Role
from app.modules.notification.application.errors import (
    NotificationConflict,
    NotificationError,
    NotificationInvalid,
    NotificationRejected,
)
from app.modules.notification.application.policies import authorize_sender, find_owned
from app.modules.notification.application.ports import NotificationAudience
from app.modules.notification.domain.models import (
    Notification,
    NotificationStatus,
    NotificationType,
)
from app.modules.notification.domain.repositories import NotificationRepository


@dataclass(frozen=True, slots=True)
class PublishNotification:
    id: str
    actor_id: str
    role: Role
    recipient_ids: list[str] | None


class PublishNotificationHandler:
    def __init__(
        self, repository: NotificationRepository, audience: NotificationAudience
    ) -> None:
        self.repository = repository
        self.audience = audience

    def handle(
        self, command: PublishNotification
    ) -> Result[Notification, NotificationError]:
        owned = find_owned(self.repository, command.id, command.actor_id)
        if not is_successful(owned):
            return Failure(owned.failure())
        item = owned.unwrap()
        if item.status is not NotificationStatus.DRAFT:
            return Failure(NotificationConflict("Only drafts can be published"))
        allowed = authorize_sender(
            self.audience,
            command.actor_id,
            command.role,
            item.type,
            item.course_class_id,
        )
        if not is_successful(allowed):
            return Failure(allowed.failure())
        if item.type is NotificationType.CLASS and command.recipient_ids is not None:
            return Failure(
                NotificationInvalid("Class recipients are derived from enrollments")
            )
        try:
            recipients = self.audience.recipients(
                item.type, item.course_class_id, command.actor_id, command.recipient_ids
            )
            if not recipients:
                return Failure(NotificationInvalid("No eligible recipients"))
            return Success(
                self.repository.publish(command.id, command.actor_id, recipients)
            )
        except NotificationRejected as rejected:
            return Failure(rejected.error)
