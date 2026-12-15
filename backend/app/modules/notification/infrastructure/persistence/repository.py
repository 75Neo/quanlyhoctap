"""SQLModel repository for in-app notifications; writes are transactional."""

from collections.abc import Sequence
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import ColumnElement, or_
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, col, func, select

from app.modules.notification.application.errors import (
    NotificationConflict,
    NotificationNotFound,
    NotificationRejected,
)
from app.modules.notification.domain.models import (
    InboxItem,
    Notification,
    NotificationStatus,
    NotificationType,
)
from app.modules.notification.infrastructure.persistence.models import (
    SqlModelNotification,
    SqlModelNotificationRecipient,
)


def _domain(row: SqlModelNotification) -> Notification:
    return Notification(
        id=str(row.id),
        sender_id=str(row.sender_id),
        course_class_id=str(row.course_class_id) if row.course_class_id else None,
        type=row.type,
        title=row.title,
        content=row.content,
        status=row.status,
        published_at=row.published_at,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


def _matches_search(search: str) -> ColumnElement[bool]:
    return or_(
        col(SqlModelNotification.title).icontains(search, autoescape=True),
        col(SqlModelNotification.content).icontains(search, autoescape=True),
    )


class SqlModelNotificationRepository:
    def __init__(self, session: Session):
        self.session = session

    def _locked(self, id: str, sender_id: str) -> SqlModelNotification:
        row = self.session.exec(
            select(SqlModelNotification)
            .where(SqlModelNotification.id == UUID(id))
            .with_for_update()
            .execution_options(populate_existing=True)
        ).first()
        if row is None or str(row.sender_id) != sender_id:
            raise NotificationRejected(NotificationNotFound())
        return row

    def create(
        self,
        sender_id: str,
        type: NotificationType,
        title: str,
        content: str,
        course_class_id: str | None,
    ) -> Notification:
        row = SqlModelNotification(
            sender_id=UUID(sender_id),
            type=type,
            title=title,
            content=content,
            course_class_id=UUID(course_class_id) if course_class_id else None,
            status=NotificationStatus.DRAFT,
        )
        self.session.add(row)
        self.session.commit()
        self.session.refresh(row)
        return _domain(row)

    def get(self, id: str) -> Notification | None:
        row = self.session.get(SqlModelNotification, UUID(id))
        return _domain(row) if row is not None else None

    def update(
        self,
        id: str,
        sender_id: str,
        title: str | None,
        content: str | None,
    ) -> Notification:
        row = self._locked(id, sender_id)
        if row.status is not NotificationStatus.DRAFT:
            raise NotificationRejected(
                NotificationConflict("Only drafts can be edited")
            )
        if title is not None:
            row.title = title
        if content is not None:
            row.content = content
        row.updated_at = datetime.now(UTC)
        self.session.commit()
        self.session.refresh(row)
        return _domain(row)

    def publish(
        self,
        id: str,
        sender_id: str,
        recipients: Sequence[str],
    ) -> Notification:
        row = self._locked(id, sender_id)
        if row.status is not NotificationStatus.DRAFT:
            raise NotificationRejected(
                NotificationConflict("Only drafts can be published")
            )
        now = datetime.now(UTC)
        row.status = NotificationStatus.PUBLISHED
        row.published_at = now
        row.updated_at = now
        for recipient in recipients:
            self.session.add(
                SqlModelNotificationRecipient(
                    notification_id=row.id, user_id=UUID(recipient)
                )
            )
        try:
            self.session.commit()
        except IntegrityError as error:
            self.session.rollback()
            raise NotificationRejected(
                NotificationConflict("Unable to publish notification")
            ) from error
        self.session.refresh(row)
        return _domain(row)

    def archive(self, id: str, sender_id: str) -> None:
        row = self._locked(id, sender_id)
        if row.status is NotificationStatus.ARCHIVED:
            raise NotificationRejected(
                NotificationConflict("Notification already archived")
            )
        row.status = NotificationStatus.ARCHIVED
        row.updated_at = datetime.now(UTC)
        self.session.commit()

    def sent(
        self,
        sender_id: str,
        page: int,
        limit: int,
        *,
        search: str | None = None,
        status: NotificationStatus | None = None,
    ) -> tuple[list[Notification], int]:
        conditions = [col(SqlModelNotification.sender_id) == UUID(sender_id)]
        if status is not None:
            conditions.append(col(SqlModelNotification.status) == status)
        if search := (search or "").strip():
            conditions.append(_matches_search(search))
        total = self.session.exec(
            select(func.count()).select_from(SqlModelNotification).where(*conditions)
        ).one()
        rows = self.session.exec(
            select(SqlModelNotification)
            .where(*conditions)
            .order_by(
                col(SqlModelNotification.created_at).desc(),
                col(SqlModelNotification.id),
            )
            .offset((page - 1) * limit)
            .limit(limit)
        ).all()
        return [_domain(row) for row in rows], total

    def inbox(
        self,
        user_id: str,
        page: int,
        limit: int,
        unread_only: bool,
        *,
        search: str | None = None,
        type: NotificationType | None = None,
    ) -> tuple[list[InboxItem], int]:
        statement = (
            select(SqlModelNotification, SqlModelNotificationRecipient)
            .join(SqlModelNotificationRecipient)
            .where(
                SqlModelNotificationRecipient.user_id == UUID(user_id),
                SqlModelNotification.status == NotificationStatus.PUBLISHED,
            )
        )
        if unread_only:
            statement = statement.where(
                col(SqlModelNotificationRecipient.read_at).is_(None)
            )
        if type is not None:
            statement = statement.where(SqlModelNotification.type == type)
        if search := (search or "").strip():
            statement = statement.where(_matches_search(search))
        total = self.session.exec(
            select(func.count()).select_from(statement.subquery())
        ).one()
        rows = self.session.exec(
            statement.order_by(
                col(SqlModelNotification.published_at).desc(),
                col(SqlModelNotification.id),
            )
            .offset((page - 1) * limit)
            .limit(limit)
        ).all()
        return [
            InboxItem(_domain(item), recipient.read_at) for item, recipient in rows
        ], total

    def mark_read(self, id: str, user_id: str) -> InboxItem | None:
        row = self.session.exec(
            select(SqlModelNotificationRecipient)
            .join(SqlModelNotification)
            .where(
                SqlModelNotificationRecipient.notification_id == UUID(id),
                SqlModelNotificationRecipient.user_id == UUID(user_id),
                SqlModelNotification.status == NotificationStatus.PUBLISHED,
            )
            .with_for_update(of=SqlModelNotificationRecipient)
        ).first()
        if row is None:
            return None
        if row.read_at is None:
            row.read_at = datetime.now(UTC)
            self.session.commit()
        item = self.session.get(SqlModelNotification, UUID(id))
        if item is None:
            return None
        return InboxItem(_domain(item), row.read_at)

    def received(self, id: str, user_id: str) -> InboxItem | None:
        result = self.session.exec(
            select(SqlModelNotification, SqlModelNotificationRecipient)
            .join(SqlModelNotificationRecipient)
            .where(
                SqlModelNotification.id == UUID(id),
                SqlModelNotificationRecipient.user_id == UUID(user_id),
                SqlModelNotification.status == NotificationStatus.PUBLISHED,
            )
        ).first()
        if result is None:
            return None
        notification, recipient = result
        return InboxItem(_domain(notification), recipient.read_at)

    def unread_count(self, user_id: str) -> int:
        return self.session.exec(
            select(func.count())
            .select_from(SqlModelNotificationRecipient)
            .join(SqlModelNotification)
            .where(
                SqlModelNotificationRecipient.user_id == UUID(user_id),
                col(SqlModelNotificationRecipient.read_at).is_(None),
                SqlModelNotification.status == NotificationStatus.PUBLISHED,
            )
        ).one()
