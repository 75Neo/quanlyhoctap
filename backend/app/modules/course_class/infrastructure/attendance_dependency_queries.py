"""Read-only queries exposed by the attendance module."""

from uuid import UUID

from sqlmodel import Session, col, select

from app.modules.course_class.infrastructure.persistence.models.sqlmodel_attendance import (
    SqlModelAttendance,
)


class SqlModelAttendanceDependencies:
    def __init__(self, session: Session) -> None:
        self.session = session

    def has_enrollment(self, enrollment_id: str) -> bool:
        return (
            self.session.exec(
                select(SqlModelAttendance.enrollment_id).where(
                    col(SqlModelAttendance.enrollment_id) == UUID(enrollment_id)
                )
            ).first()
            is not None
        )

    def has_session(self, class_session_id: str) -> bool:
        return (
            self.session.exec(
                select(SqlModelAttendance.class_session_id).where(
                    col(SqlModelAttendance.class_session_id) == UUID(class_session_id)
                )
            ).first()
            is not None
        )

    def has_lecturer_marks(self, lecturer_id: str) -> bool:
        return (
            self.session.exec(
                select(SqlModelAttendance.enrollment_id).where(
                    col(SqlModelAttendance.marked_by) == UUID(lecturer_id)
                )
            ).first()
            is not None
        )
