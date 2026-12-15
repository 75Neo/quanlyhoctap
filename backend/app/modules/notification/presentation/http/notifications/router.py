"""HTTP endpoints for sent notifications and each user's inbox."""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.modules.auth.api import Role
from app.modules.auth.http_api import CurrentUser, require_roles, verify_request_origin
from app.modules.notification.application.commands.notifications import (
    ArchiveNotification,
    CreateNotification,
    MarkNotificationRead,
    PublishNotification,
    UpdateNotification,
)
from app.modules.notification.application.queries.notifications import (
    CountUnreadNotifications,
    GetNotificationDetail,
    ListInbox,
    ListSentNotifications,
)
from app.modules.notification.domain.models import (
    InboxItem,
    Notification,
    NotificationStatus,
    NotificationType,
)
from app.modules.notification.presentation.http.dependencies import (
    NotificationCommandsDependency,
    NotificationQueriesDependency,
)
from app.modules.notification.presentation.http.errors import unwrap_result

Title = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)
]
Content = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=10000)
]

notification_router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"],
    dependencies=[Depends(verify_request_origin)],
)
senders = [Depends(require_roles(Role.ADMIN, Role.ACADEMIC_AFFAIRS, Role.LECTURER))]


class CreateNotificationBody(BaseModel):
    type: NotificationType
    title: Title
    content: Content
    course_class_id: UUID | None = None


class UpdateNotificationBody(BaseModel):
    title: Title | None = None
    content: Content | None = None


class PublishNotificationBody(BaseModel):
    # None broadcasts to active users for GENERAL/ACADEMIC. CLASS derives enrollments.
    recipient_ids: list[UUID] | None = Field(default=None, max_length=500)


class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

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


class NotificationPage(BaseModel):
    items: list[NotificationResponse]
    page: int
    limit: int
    total: int


class InboxNotificationResponse(NotificationResponse):
    read_at: datetime | None


class InboxPage(BaseModel):
    items: list[InboxNotificationResponse]
    page: int
    limit: int
    total: int


def _inbox_item(item: InboxItem) -> InboxNotificationResponse:
    return InboxNotificationResponse(
        **NotificationResponse.model_validate(item.notification).model_dump(),
        read_at=item.read_at,
    )


@notification_router.post(
    "",
    response_model=NotificationResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=senders,
)
def create_notification(
    body: CreateNotificationBody,
    user: CurrentUser,
    commands: NotificationCommandsDependency,
) -> Notification:
    return unwrap_result(
        commands.create.handle(
            CreateNotification(
                user.id,
                user.role,
                body.type,
                body.title,
                body.content,
                str(body.course_class_id) if body.course_class_id else None,
            )
        )
    )


@notification_router.get("/inbox", response_model=InboxPage)
def list_inbox(
    user: CurrentUser,
    queries: NotificationQueriesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    unread_only: bool = False,
    search: str | None = Query(default=None, max_length=200),
    type: NotificationType | None = None,
) -> InboxPage:
    listed = queries.inbox.handle(
        ListInbox(user.id, page, limit, unread_only, search=search, type=type)
    )
    return InboxPage(
        items=[_inbox_item(item) for item in listed.items],
        page=page,
        limit=limit,
        total=listed.total,
    )


@notification_router.get("/unread-count")
def notification_unread_count(
    user: CurrentUser, queries: NotificationQueriesDependency
) -> dict[str, int]:
    return {
        "unread_count": queries.unread_count.handle(CountUnreadNotifications(user.id))
    }


@notification_router.get(
    "/sent",
    response_model=NotificationPage,
    dependencies=senders,
)
def list_sent(
    user: CurrentUser,
    queries: NotificationQueriesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None, max_length=200),
    status: NotificationStatus | None = None,
) -> NotificationPage:
    listed = queries.sent.handle(
        ListSentNotifications(user.id, page, limit, search=search, status=status)
    )
    return NotificationPage(
        items=[NotificationResponse.model_validate(item) for item in listed.items],
        page=page,
        limit=limit,
        total=listed.total,
    )


@notification_router.get("/{notification_id}", response_model=InboxNotificationResponse)
def notification_detail(
    notification_id: UUID, user: CurrentUser, queries: NotificationQueriesDependency
) -> InboxNotificationResponse:
    return _inbox_item(
        unwrap_result(
            queries.detail.handle(GetNotificationDetail(str(notification_id), user.id))
        )
    )


@notification_router.patch(
    "/{notification_id}",
    response_model=NotificationResponse,
    dependencies=senders,
)
def update_notification(
    notification_id: UUID,
    body: UpdateNotificationBody,
    user: CurrentUser,
    commands: NotificationCommandsDependency,
) -> Notification:
    if not body.model_fields_set or any(
        getattr(body, key) is None for key in body.model_fields_set
    ):
        raise HTTPException(
            status_code=422, detail="At least one non-null field is required"
        )
    return unwrap_result(
        commands.update.handle(
            UpdateNotification(str(notification_id), user.id, body.title, body.content)
        )
    )


@notification_router.post(
    "/{notification_id}/publish",
    response_model=NotificationResponse,
    dependencies=senders,
)
def publish_notification(
    notification_id: UUID,
    body: PublishNotificationBody,
    user: CurrentUser,
    commands: NotificationCommandsDependency,
) -> Notification:
    return unwrap_result(
        commands.publish.handle(
            PublishNotification(
                str(notification_id),
                user.id,
                user.role,
                [str(recipient) for recipient in body.recipient_ids]
                if body.recipient_ids is not None
                else None,
            )
        )
    )


@notification_router.post(
    "/{notification_id}/read",
    response_model=InboxNotificationResponse,
)
def mark_notification_read(
    notification_id: UUID,
    user: CurrentUser,
    commands: NotificationCommandsDependency,
) -> InboxNotificationResponse:
    return _inbox_item(
        unwrap_result(
            commands.mark_read.handle(
                MarkNotificationRead(str(notification_id), user.id)
            )
        )
    )


@notification_router.delete(
    "/{notification_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=senders,
)
def archive_notification(
    notification_id: UUID,
    user: CurrentUser,
    commands: NotificationCommandsDependency,
) -> Response:
    unwrap_result(
        commands.archive.handle(ArchiveNotification(str(notification_id), user.id))
    )
    return Response(status_code=204)


__all__ = ["notification_router"]
