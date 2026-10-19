"""Read-only queries exposed by the grading module."""

from uuid import UUID

from sqlmodel import Session, col, select

from app.modules.grading.infrastructure.persistence.models.sqlmodel_grade import (
    SqlModelGrade,
)


class SqlModelGradingDependencies:
    def __init__(self, session: Session) -> None:
        self.session = session

    def has_enrollment(self, enrollment_id: str) -> bool:
        return (
            self.session.exec(
                select(SqlModelGrade.enrollment_id).where(
                    col(SqlModelGrade.enrollment_id) == UUID(enrollment_id)
                )
            ).first()
            is not None
        )

    def has_component(self, component_id: str) -> bool:
        return (
            self.session.exec(
                select(SqlModelGrade.grade_component_id).where(
                    col(SqlModelGrade.grade_component_id) == UUID(component_id)
                )
            ).first()
            is not None
        )

    def has_lecturer_grades(self, lecturer_id: str) -> bool:
        return (
            self.session.exec(
                select(SqlModelGrade.enrollment_id).where(
                    col(SqlModelGrade.updated_by) == UUID(lecturer_id)
                )
            ).first()
            is not None
        )

    def has_lecturer_grades_for_enrollments(
        self, lecturer_id: str, enrollment_ids: list[str]
    ) -> bool:
        if not enrollment_ids:
            return False
        return (
            self.session.exec(
                select(SqlModelGrade.enrollment_id).where(
                    col(SqlModelGrade.updated_by) == UUID(lecturer_id),
                    col(SqlModelGrade.enrollment_id).in_(
                        [UUID(id) for id in enrollment_ids]
                    ),
                )
            ).first()
            is not None
        )
