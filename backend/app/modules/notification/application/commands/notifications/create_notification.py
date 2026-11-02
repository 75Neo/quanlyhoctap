"""Save a draft notification after checking who may send it."""

from dataclasses import dataclass

from returns.pipeline import is_successful
from returns.result import Failure, Result, Success

from app.modules.auth.api import Role
from app.modules.notification.application.errors import (
    NotificationError,
)
from app.modules.notification.application.policies import authorize_sender
from app.modules.notification.application.ports import NotificationAudience
from app.modules.notification.domain.models import (
    Notification,
    NotificationType,
)
from app.modules.notification.domain.repositories import NotificationRepository


@dataclass(frozen=True, slots=True)
class CreateNotification:
    actor_id: str
    role: Role
    type: NotificationType
    title: str
    content: str
    course_class_id: str | None


class CreateNotificationHandler:
    def __init__(
        self, repository: NotificationRepository, audience: NotificationAudience
    ) -> None:
        self.repository = repository
        self.audience = audience

    def handle(
        self, command: CreateNotification
    ) -> Result[Notification, NotificationError]:
        allowed = authorize_sender(
            self.audience,
            command.actor_id,
            command.role,
            command.type,
            command.course_class_id,
        )
        if not is_successful(allowed):
            return Failure(allowed.failure())
        return Success(
            self.repository.create(
                command.actor_id,
                command.type,
                command.title,
                command.content,
                command.course_class_id,
            )
        )
