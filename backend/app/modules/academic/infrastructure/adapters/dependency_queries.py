"""Read-only queries exposed by the course module to other modules."""

from uuid import UUID

from sqlmodel import Session, col, select

from app.modules.academic.infrastructure.persistence.models.sqlmodel_course_prerequisite import (
    SqlModelCoursePrerequisite,
)


class SqlModelCourseDependencies:
    def __init__(self, session: Session) -> None:
        self.session = session

    def has_prerequisite_link(self, course_id: str) -> bool:
        uid = UUID(course_id)
        return (
            self.session.exec(
                select(SqlModelCoursePrerequisite.course_id).where(
                    col(SqlModelCoursePrerequisite.course_id) == uid
                )
            ).first()
            is not None
            or self.session.exec(
                select(SqlModelCoursePrerequisite.course_id).where(
                    col(SqlModelCoursePrerequisite.prerequisite_course_id) == uid
                )
            ).first()
            is not None
        )
