"""Composition of notification commands and queries."""

from sqlmodel import Session

from app.modules.notification.application.commands import NotificationCommands
from app.modules.notification.application.commands.notifications import (
    ArchiveNotificationHandler,
    CreateNotificationHandler,
    MarkNotificationReadHandler,
    PublishNotificationHandler,
    UpdateNotificationHandler,
)
from app.modules.notification.application.queries import NotificationQueries
from app.modules.notification.application.queries.notifications import (
    CountUnreadNotificationsHandler,
    GetNotificationDetailHandler,
    ListInboxHandler,
    ListSentNotificationsHandler,
)
from app.modules.notification.infrastructure.adapters import (
    SqlModelNotificationAudience,
)
from app.modules.notification.infrastructure.persistence import (
    SqlModelNotificationRepository,
)


def build_notification_commands(session: Session) -> NotificationCommands:
    repository = SqlModelNotificationRepository(session)
    audience = SqlModelNotificationAudience(session)
    return NotificationCommands(
        create=CreateNotificationHandler(repository, audience),
        update=UpdateNotificationHandler(repository),
        publish=PublishNotificationHandler(repository, audience),
        archive=ArchiveNotificationHandler(repository),
        mark_read=MarkNotificationReadHandler(repository),
    )


def build_notification_queries(session: Session) -> NotificationQueries:
    repository = SqlModelNotificationRepository(session)
    return NotificationQueries(
        sent=ListSentNotificationsHandler(repository),
        inbox=ListInboxHandler(repository),
        detail=GetNotificationDetailHandler(repository),
        unread_count=CountUnreadNotificationsHandler(repository),
    )
