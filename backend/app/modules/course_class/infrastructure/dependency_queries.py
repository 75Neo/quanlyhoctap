"""Read-only queries exposed by the course-class module."""

from uuid import UUID

from sqlmodel import Session, col, select

from app.modules.course_class.domain.enums import GradingStatus
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_course_class import (
    SqlModelCourseClass,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_teaching_assignment import (
    SqlModelTeachingAssignment,
)


class SqlModelCourseClassDependencies:
    def __init__(self, session: Session) -> None:
        self.session = session

    def has_course(self, course_id: str) -> bool:
        return (
            self.session.exec(
                select(SqlModelCourseClass.id).where(
                    col(SqlModelCourseClass.course_id) == UUID(course_id)
                )
            ).first()
            is not None
        )

    def has_semester(self, semester_id: str) -> bool:
        return (
            self.session.exec(
                select(SqlModelCourseClass.id).where(
                    col(SqlModelCourseClass.semester_id) == UUID(semester_id)
                )
            ).first()
            is not None
        )

    def has_teaching_assignments(self, course_class_id: str) -> bool:
        return (
            self.session.exec(
                select(SqlModelTeachingAssignment.course_class_id).where(
                    col(SqlModelTeachingAssignment.course_class_id)
                    == UUID(course_class_id)
                )
            ).first()
            is not None
        )

    def has_lecturer_assignment(self, lecturer_id: str) -> bool:
        return (
            self.session.exec(
                select(SqlModelTeachingAssignment.lecturer_id).where(
                    col(SqlModelTeachingAssignment.lecturer_id) == UUID(lecturer_id)
                )
            ).first()
            is not None
        )

    def has_lecturer_finalization(self, lecturer_id: str) -> bool:
        return (
            self.session.exec(
                select(SqlModelCourseClass.id).where(
                    col(SqlModelCourseClass.finalized_by) == UUID(lecturer_id)
                )
            ).first()
            is not None
        )

    def is_finalized(self, course_class_id: str) -> bool:
        row = self.session.get(
            SqlModelCourseClass, UUID(course_class_id), with_for_update=True
        )
        return row is not None and row.grading_status == GradingStatus.FINALIZED
