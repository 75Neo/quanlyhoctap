from datetime import UTC, datetime
from uuid import UUID, uuid4

import sqlalchemy as sa
from sqlmodel import Enum, Field, SQLModel

from app.modules.notification.domain.models import NotificationStatus, NotificationType


class SqlModelNotification(SQLModel, table=True):
    __tablename__ = "notification"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    sender_id: UUID = Field(index=True)
    course_class_id: UUID | None = Field(default=None, index=True)
    type: NotificationType = Field(
        sa_type=Enum(NotificationType, name="notification_type")
    )
    title: str = Field(max_length=200)
    content: str = Field(sa_type=sa.Text())
    status: NotificationStatus = Field(
        sa_type=Enum(NotificationStatus, name="notification_status")
    )
    published_at: datetime | None = Field(
        default=None, sa_type=sa.DateTime(timezone=True)
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC), sa_type=sa.DateTime(timezone=True)
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC), sa_type=sa.DateTime(timezone=True)
    )


class SqlModelNotificationRecipient(SQLModel, table=True):
    __tablename__ = "notification_recipient"

    notification_id: UUID = Field(
        foreign_key="notification.id", ondelete="CASCADE", primary_key=True
    )
    user_id: UUID = Field(primary_key=True, index=True)
    read_at: datetime | None = Field(default=None, sa_type=sa.DateTime(timezone=True))
