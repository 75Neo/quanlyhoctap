"""Resolves who may send to, and who receives, a notification."""

from collections.abc import Sequence
from uuid import UUID

from sqlmodel import Session, col, select

from app.modules.auth.api import Role, SqlModelUser, UserStatus
from app.modules.course_class.api import (
    CourseClassStatus,
    SqlModelCourseClass,
    SqlModelTeachingAssignment,
)
from app.modules.enrollment.api import EnrollmentStatus, SqlModelEnrollment
from app.modules.notification.application.errors import (
    NotificationInvalid,
    NotificationRejected,
)
from app.modules.notification.domain.models import NotificationType


class SqlModelNotificationAudience:
    def __init__(self, session: Session):
        self.session = session

    def lecturer_teaches(self, lecturer_id: str, class_id: str) -> bool:
        statement = (
            select(SqlModelTeachingAssignment.course_class_id)
            .join(
                SqlModelCourseClass,
                col(SqlModelCourseClass.id)
                == col(SqlModelTeachingAssignment.course_class_id),
            )
            .where(
                SqlModelTeachingAssignment.lecturer_id == UUID(lecturer_id),
                SqlModelTeachingAssignment.course_class_id == UUID(class_id),
                col(SqlModelCourseClass.status) != CourseClassStatus.CANCELLED,
            )
        )
        return self.session.exec(statement).first() is not None

    def recipients(
        self,
        type: NotificationType,
        class_id: str | None,
        sender_id: str,
        selected: Sequence[str] | None,
    ) -> list[str]:
        if type is NotificationType.CLASS:
            if class_id is None:
                raise NotificationRejected(NotificationInvalid("Class required"))
            statement = (
                select(SqlModelEnrollment.student_id)
                .join(
                    SqlModelUser,
                    col(SqlModelUser.id) == col(SqlModelEnrollment.student_id),
                )
                .where(
                    SqlModelEnrollment.course_class_id == UUID(class_id),
                    col(SqlModelEnrollment.status).in_(
                        [EnrollmentStatus.REGISTERED, EnrollmentStatus.COMPLETED]
                    ),
                    SqlModelUser.status == UserStatus.ACTIVE,
                    SqlModelUser.role == Role.STUDENT,
                )
            )
        else:
            statement = select(SqlModelUser.id).where(
                SqlModelUser.status == UserStatus.ACTIVE,
                SqlModelUser.id != UUID(sender_id),
            )
            if selected is not None:
                ids = {UUID(value) for value in selected}
                statement = statement.where(col(SqlModelUser.id).in_(ids))
        recipients = {str(value) for value in self.session.exec(statement).all()}
        if (
            type is not NotificationType.CLASS
            and selected is not None
            and recipients != set(selected)
        ):
            raise NotificationRejected(
                NotificationInvalid(
                    "Recipients must be active users other than the sender"
                )
            )
        return sorted(recipients)
