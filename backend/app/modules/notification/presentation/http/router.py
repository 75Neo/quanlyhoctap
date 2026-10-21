"""HTTP endpoints for sent notifications and each user's inbox."""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, Response, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from sqlmodel import Session

from app.modules.auth.domain.types import Role
from app.modules.auth.presentation.http import (
    CurrentUser,
    require_roles,
    verify_request_origin,
)
from app.modules.notification.application.service import (
    NotificationConflict,
    NotificationError,
    NotificationForbidden,
    NotificationInvalid,
    NotificationNotFound,
    NotificationService,
)
from app.modules.notification.domain.models import (
    InboxItem,
    Notification,
    NotificationStatus,
    NotificationType,
)
from app.resources import ResourcesDependency, get_session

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


def get_notification_service(
    resources: ResourcesDependency,
    session: Annotated[Session, Depends(get_session)],
) -> NotificationService:
    return resources.notification_use_cases(session)


NotificationDependency = Annotated[
    NotificationService, Depends(get_notification_service)
]


async def notification_error_handler(
    _request: Request, error: Exception
) -> JSONResponse:
    code = (
        404
        if isinstance(error, NotificationNotFound)
        else 403
        if isinstance(error, NotificationForbidden)
        else 409
        if isinstance(error, NotificationConflict)
        else 422
    )
    return JSONResponse(status_code=code, content={"detail": str(error)})


@notification_router.post(
    "",
    response_model=NotificationResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=senders,
)
def create_notification(
    body: CreateNotificationBody,
    user: CurrentUser,
    service: NotificationDependency,
) -> Notification:
    return service.create(
        user.id,
        user.role,
        body.type,
        body.title,
        body.content,
        str(body.course_class_id) if body.course_class_id else None,
    )


@notification_router.get("/inbox", response_model=InboxPage)
def list_inbox(
    user: CurrentUser,
    service: NotificationDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    unread_only: bool = False,
) -> InboxPage:
    items, total = service.inbox(user.id, page, limit, unread_only)
    return InboxPage(
        items=[_inbox_item(item) for item in items],
        page=page,
        limit=limit,
        total=total,
    )


@notification_router.get("/unread-count")
def notification_unread_count(
    user: CurrentUser, service: NotificationDependency
) -> dict[str, int]:
    return {"unread_count": service.unread_count(user.id)}


@notification_router.get(
    "/sent",
    response_model=NotificationPage,
    dependencies=senders,
)
def list_sent(
    user: CurrentUser,
    service: NotificationDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
) -> NotificationPage:
    items, total = service.sent(user.id, page, limit)
    return NotificationPage(
        items=[NotificationResponse.model_validate(item) for item in items],
        page=page,
        limit=limit,
        total=total,
    )


@notification_router.get("/{notification_id}", response_model=InboxNotificationResponse)
def notification_detail(
    notification_id: UUID, user: CurrentUser, service: NotificationDependency
) -> InboxNotificationResponse:
    return _inbox_item(service.detail(str(notification_id), user.id))


@notification_router.patch(
    "/{notification_id}",
    response_model=NotificationResponse,
    dependencies=senders,
)
def update_notification(
    notification_id: UUID,
    body: UpdateNotificationBody,
    user: CurrentUser,
    service: NotificationDependency,
) -> Notification:
    if not body.model_fields_set or any(
        getattr(body, key) is None for key in body.model_fields_set
    ):
        raise NotificationInvalid("At least one non-null field is required")
    return service.update(str(notification_id), user.id, body.title, body.content)


@notification_router.post(
    "/{notification_id}/publish",
    response_model=NotificationResponse,
    dependencies=senders,
)
def publish_notification(
    notification_id: UUID,
    body: PublishNotificationBody,
    user: CurrentUser,
    service: NotificationDependency,
) -> Notification:
    return service.publish(
        str(notification_id),
        user.id,
        user.role,
        [str(recipient) for recipient in body.recipient_ids]
        if body.recipient_ids is not None
        else None,
    )


@notification_router.post(
    "/{notification_id}/read",
    response_model=InboxNotificationResponse,
)
def mark_notification_read(
    notification_id: UUID,
    user: CurrentUser,
    service: NotificationDependency,
) -> InboxNotificationResponse:
    return _inbox_item(service.mark_read(str(notification_id), user.id))


@notification_router.delete(
    "/{notification_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=senders,
)
def archive_notification(
    notification_id: UUID,
    user: CurrentUser,
    service: NotificationDependency,
) -> Response:
    service.archive(str(notification_id), user.id)
    return Response(status_code=204)


__all__ = ["NotificationError", "notification_error_handler", "notification_router"]
