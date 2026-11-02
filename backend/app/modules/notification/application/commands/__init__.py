"""Commands handled by the notification module."""

from dataclasses import dataclass

from .notifications import (
    ArchiveNotificationHandler,
    CreateNotificationHandler,
    MarkNotificationReadHandler,
    PublishNotificationHandler,
    UpdateNotificationHandler,
)


@dataclass(frozen=True, slots=True)
class NotificationCommands:
    create: CreateNotificationHandler
    update: UpdateNotificationHandler
    publish: PublishNotificationHandler
    archive: ArchiveNotificationHandler
    mark_read: MarkNotificationReadHandler


__all__ = ["NotificationCommands"]
