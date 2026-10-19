"""Finalize all grades in a class in one transaction."""

from dataclasses import replace
from datetime import UTC, datetime
from decimal import Decimal
from typing import Protocol

from app.modules.course_class.domain.entities.course_class import CourseClass
from app.modules.course_class.domain.types import CourseClassStatus, GradingStatus
from app.modules.enrollment.domain.entities.enrollment import Enrollment
from app.modules.enrollment.domain.types import CourseResult
from app.modules.grading.domain.entities.grade import Grade
from app.modules.grading.domain.entities.grade_component import GradeComponent
from app.modules.grading.domain.types.grading_scale import (
    ATTENDANCE_COMPONENT,
    EXAM_COMPONENT,
    MAX_SCORE,
    letter_grade,
)
from app.shared.resource_errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)
from app.shared.result import Err, Ok, Result


class GradeFinalizationGateway(Protocol):
    def get_class(self, course_class_id: str) -> CourseClass | None: ...

    def lecturer_is_assigned(self, course_class_id: str, actor_id: str) -> bool: ...

    def components_for_class(self, course_class_id: str) -> list[GradeComponent]: ...

    def enrollments_for_class(self, course_class_id: str) -> list[Enrollment]: ...

    def grades_for_class(self, course_class_id: str) -> list[Grade]: ...

    def save_finalization(
        self,
        course_class: CourseClass,
        results: dict[str, tuple[Decimal, str, CourseResult]],
    ) -> None: ...


class FinalizeGradesUseCase:
    def __init__(self, gateway: GradeFinalizationGateway) -> None:
        self.gateway = gateway

    def execute(
        self, course_class_id: str, actor_id: str
    ) -> Result[CourseClass, ResourceError]:
        course_class = self.gateway.get_class(course_class_id)
        if course_class is None:
            return Err(ResourceNotFound("Course Class"))
        if course_class.grading_status == GradingStatus.FINALIZED:
            return Err(ResourceConflict("Grades already finalized"))
        if course_class.status == CourseClassStatus.CANCELLED:
            return Err(ResourceConflict("Cannot finalize grades for a cancelled class"))
        if course_class.status != CourseClassStatus.CLOSED:
            return Err(
                ResourceConflict("Close the course class before finalizing grades")
            )
        if not self.gateway.lecturer_is_assigned(course_class_id, actor_id):
            return Err(
                ResourceConflict("Lecturer is not assigned to this course class")
            )

        components = self.gateway.components_for_class(course_class_id)
        if not components or sum((c.weight for c in components), Decimal(0)) != 100:
            return Err(ResourceConflict("Grade component weights must total 100"))
        names = [component.name for component in components]
        if (
            names.count(ATTENDANCE_COMPONENT) != 1
            or names.count(EXAM_COMPONENT) != 1
            or len(components) < 3
        ):
            return Err(
                ResourceConflict("Attendance, exam and at least one test are required")
            )
        if any(component.max_score != MAX_SCORE for component in components):
            return Err(ResourceConflict("All grades must use the 10-point scale"))

        grades = {
            (g.enrollment_id, g.grade_component_id): g.score
            for g in self.gateway.grades_for_class(course_class_id)
        }
        results: dict[str, tuple[Decimal, str, CourseResult]] = {}
        enrollments = self.gateway.enrollments_for_class(course_class_id)
        if not enrollments:
            return Err(ResourceConflict("Class has no active enrollments to finalize"))
        for enrollment in enrollments:
            total = Decimal(0)
            for component in components:
                score = grades.get((enrollment.id, component.id))
                if score is None:
                    return Err(
                        ResourceConflict(
                            "Every enrollment must have all grade components"
                        )
                    )
                if not 0 <= score <= MAX_SCORE:
                    return Err(ResourceConflict("Grade must be between 0 and 10"))
                total += score * component.weight / 100
            final_score = total.quantize(Decimal("0.01"))
            results[enrollment.id] = (
                final_score,
                letter_grade(final_score),
                CourseResult.PASS if final_score >= 5 else CourseResult.FAIL,
            )

        finalized = replace(
            course_class,
            grading_status=GradingStatus.FINALIZED,
            finalized_by=actor_id,
            finalized_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
        )
        try:
            self.gateway.save_finalization(finalized, results)
        except StorageConflict:
            return Err(
                ResourceConflict("Could not finalize grades due to concurrent changes")
            )
        return Ok(finalized)
