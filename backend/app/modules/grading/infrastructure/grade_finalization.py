"""Atomic persistence for grading finalization across course class and enrollment."""

from uuid import UUID

from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import Session, col, select

from app.modules.course_class.domain.entities.course_class import CourseClass
from app.modules.course_class.domain.enums import GradingStatus
from app.modules.course_class.infrastructure.persistence.mappers.sqlmodel_course_class_mapper import (
    SqlModelCourseClassMapper,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_course_class import (
    SqlModelCourseClass,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_teaching_assignment_repository import (
    SqlModelTeachingAssignmentRepository,
)
from app.modules.enrollment.domain.entities.enrollment import Enrollment
from app.modules.enrollment.domain.enums import EnrollmentStatus
from app.modules.enrollment.infrastructure.persistence.mappers.sqlmodel_enrollment_mapper import (
    SqlModelEnrollmentMapper,
)
from app.modules.enrollment.infrastructure.persistence.models.sqlmodel_enrollment import (
    SqlModelEnrollment,
)
from app.modules.grading.domain.entities.grade import Grade
from app.modules.grading.domain.entities.grade_component import GradeComponent
from app.modules.grading.infrastructure.persistence.mappers.sqlmodel_grade_component_mapper import (
    SqlModelGradeComponentMapper,
)
from app.modules.grading.infrastructure.persistence.mappers.sqlmodel_grade_mapper import (
    SqlModelGradeMapper,
)
from app.modules.grading.infrastructure.persistence.models.sqlmodel_grade import (
    SqlModelGrade,
)
from app.modules.grading.infrastructure.persistence.models.sqlmodel_grade_component import (
    SqlModelGradeComponent,
)
from app.shared.resource_errors import StorageConflict


class SqlModelGradeFinalizationGateway:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_class(self, course_class_id: str) -> CourseClass | None:
        row = self.session.get(
            SqlModelCourseClass, UUID(course_class_id), with_for_update=True
        )
        return SqlModelCourseClassMapper.to_domain(row) if row is not None else None

    def lecturer_is_assigned(self, course_class_id: str, actor_id: str) -> bool:
        return (
            SqlModelTeachingAssignmentRepository(
                self.session
            ).get_by_course_class_id_and_lecturer_id(course_class_id, actor_id)
            is not None
        )

    def components_for_class(self, course_class_id: str) -> list[GradeComponent]:
        rows = self.session.exec(
            select(SqlModelGradeComponent).where(
                col(SqlModelGradeComponent.course_class_id) == UUID(course_class_id)
            )
        ).all()
        return [SqlModelGradeComponentMapper.to_domain(row) for row in rows]

    def enrollments_for_class(self, course_class_id: str) -> list[Enrollment]:
        rows = self.session.exec(
            select(SqlModelEnrollment).where(
                col(SqlModelEnrollment.course_class_id) == UUID(course_class_id),
                col(SqlModelEnrollment.status) == EnrollmentStatus.REGISTERED,
            )
        ).all()
        return [SqlModelEnrollmentMapper.to_domain(row) for row in rows]

    def grades_for_class(self, course_class_id: str) -> list[Grade]:
        enrollment_ids = select(SqlModelEnrollment.id).where(
            col(SqlModelEnrollment.course_class_id) == UUID(course_class_id),
            col(SqlModelEnrollment.status) == EnrollmentStatus.REGISTERED,
        )
        rows = self.session.exec(
            select(SqlModelGrade).where(
                col(SqlModelGrade.enrollment_id).in_(enrollment_ids)
            )
        ).all()
        return [SqlModelGradeMapper.to_domain(row) for row in rows]

    def save_finalization(
        self, course_class: CourseClass, results: dict[str, tuple]
    ) -> None:
        try:
            row = self.session.get(
                SqlModelCourseClass, UUID(course_class.id), with_for_update=True
            )
            if row is None or row.grading_status == GradingStatus.FINALIZED:
                raise StorageConflict()
            row.grading_status = course_class.grading_status
            row.finalized_by = (
                UUID(course_class.finalized_by) if course_class.finalized_by else None
            )
            row.finalized_at = course_class.finalized_at
            row.updated_at = course_class.updated_at
            for enrollment_id, (score, letter, result) in results.items():
                enrollment = self.session.get(
                    SqlModelEnrollment, UUID(enrollment_id), with_for_update=True
                )
                if (
                    enrollment is None
                    or enrollment.status != EnrollmentStatus.REGISTERED
                ):
                    raise StorageConflict()
                enrollment.status = EnrollmentStatus.COMPLETED
                enrollment.final_score = score
                enrollment.letter_grade = letter
                enrollment.result = result
            self.session.commit()
        except (IntegrityError, SQLAlchemyError, StorageConflict) as error:
            self.session.rollback()
            raise StorageConflict() from error
