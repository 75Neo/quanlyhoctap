"""FastAPI dependencies that hand routers the notification bundles."""

from typing import Annotated

from fastapi import Depends

from app.container import ContainerDependency, SessionDependency
from app.modules.notification.application.commands import NotificationCommands
from app.modules.notification.application.queries import NotificationQueries


def get_notification_commands(
    container: ContainerDependency, session: SessionDependency
) -> NotificationCommands:
    return container.notification_commands(session)


NotificationCommandsDependency = Annotated[
    NotificationCommands, Depends(get_notification_commands)
]


def get_notification_queries(
    container: ContainerDependency, session: SessionDependency
) -> NotificationQueries:
    return container.notification_queries(session)


NotificationQueriesDependency = Annotated[
    NotificationQueries, Depends(get_notification_queries)
]

__all__ = [
    "NotificationCommandsDependency",
    "NotificationQueriesDependency",
    "get_notification_commands",
    "get_notification_queries",
]
