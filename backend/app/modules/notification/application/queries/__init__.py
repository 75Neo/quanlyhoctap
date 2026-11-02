"""Queries handled by the notification module."""

from dataclasses import dataclass

from .notifications import (
    CountUnreadNotificationsHandler,
    GetNotificationDetailHandler,
    ListInboxHandler,
    ListSentNotificationsHandler,
)


@dataclass(frozen=True, slots=True)
class NotificationQueries:
    sent: ListSentNotificationsHandler
    inbox: ListInboxHandler
    detail: GetNotificationDetailHandler
    unread_count: CountUnreadNotificationsHandler


__all__ = ["NotificationQueries"]
