from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum


class NotificationType(StrEnum):
    CLASS = "CLASS"
    ACADEMIC = "ACADEMIC"
    GENERAL = "GENERAL"


class NotificationStatus(StrEnum):
    DRAFT = "DRAFT"
    PUBLISHED = "PUBLISHED"
    ARCHIVED = "ARCHIVED"


@dataclass(frozen=True, slots=True)
class Notification:
    id: str
    sender_id: str
    course_class_id: str | None
    type: NotificationType
    title: str
    content: str
    status: NotificationStatus
    published_at: datetime | None
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True, slots=True)
class InboxItem:
    notification: Notification
    read_at: datetime | None
