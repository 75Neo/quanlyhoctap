"""Sender and ownership rules shared by the notification commands."""

from returns.result import Failure, Result, Success

from app.modules.auth.api import Role
from app.modules.notification.application.errors import (
    NotificationError,
    NotificationForbidden,
    NotificationInvalid,
    NotificationNotFound,
)
from app.modules.notification.application.ports import NotificationAudience
from app.modules.notification.domain.models import Notification, NotificationType
from app.modules.notification.domain.repositories import NotificationRepository


def authorize_sender(
    audience: NotificationAudience,
    actor_id: str,
    role: Role,
    type: NotificationType,
    class_id: str | None,
) -> Result[None, NotificationError]:
    if type is NotificationType.CLASS:
        if (
            role is not Role.LECTURER
            or class_id is None
            or not audience.lecturer_teaches(actor_id, class_id)
        ):
            return Failure(
                NotificationForbidden("Only an assigned lecturer can notify a class")
            )
    elif class_id is not None:
        return Failure(
            NotificationInvalid("Only CLASS notifications can specify a class")
        )
    elif type is NotificationType.ACADEMIC and role is not Role.ACADEMIC_AFFAIRS:
        return Failure(NotificationForbidden("Academic affairs role required"))
    elif type is NotificationType.GENERAL and role not in (
        Role.ADMIN,
        Role.ACADEMIC_AFFAIRS,
    ):
        return Failure(NotificationForbidden("Admin or academic affairs role required"))
    return Success(None)


def find_owned(
    repository: NotificationRepository, id: str, actor_id: str
) -> Result[Notification, NotificationError]:
    item = repository.get(id)
    if item is None or item.sender_id != actor_id:
        return Failure(NotificationNotFound())
    return Success(item)
