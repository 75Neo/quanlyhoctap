"""Composition root for notification operations."""

from sqlmodel import Session

from .application import NotificationService
from .infrastructure.repository import (
    SqlModelNotificationAudience,
    SqlModelNotificationRepository,
)


def build_notification_service(session: Session) -> NotificationService:
    return NotificationService(
        SqlModelNotificationRepository(session), SqlModelNotificationAudience(session)
    )
