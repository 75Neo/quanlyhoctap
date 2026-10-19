"""Read-only queries exposed by the enrollment module."""

from uuid import UUID

from sqlmodel import Session, col, select

from app.modules.enrollment.domain.types import EnrollmentStatus
from app.modules.enrollment.infrastructure.persistence.models.sqlmodel_enrollment import (
    SqlModelEnrollment,
)


class SqlModelEnrollmentDependencies:
    def __init__(self, session: Session) -> None:
        self.session = session

    def has_course_class(self, course_class_id: str) -> bool:
        return (
            self.session.exec(
                select(SqlModelEnrollment.id).where(
                    col(SqlModelEnrollment.course_class_id) == UUID(course_class_id)
                )
            ).first()
            is not None
        )

    def has_registration_period(self, period_id: str) -> bool:
        return (
            self.session.exec(
                select(SqlModelEnrollment.id).where(
                    col(SqlModelEnrollment.registration_period_id) == UUID(period_id)
                )
            ).first()
            is not None
        )

    def has_student(self, student_id: str) -> bool:
        return (
            self.session.exec(
                select(SqlModelEnrollment.id).where(
                    col(SqlModelEnrollment.student_id) == UUID(student_id)
                )
            ).first()
            is not None
        )

    def is_completed(self, enrollment_id: str) -> bool:
        row = self.session.get(SqlModelEnrollment, UUID(enrollment_id))
        return row is not None and row.status == EnrollmentStatus.COMPLETED

    def ids_for_class(self, course_class_id: str) -> list[str]:
        return [
            str(id)
            for id in self.session.exec(
                select(SqlModelEnrollment.id).where(
                    col(SqlModelEnrollment.course_class_id) == UUID(course_class_id)
                )
            ).all()
        ]
