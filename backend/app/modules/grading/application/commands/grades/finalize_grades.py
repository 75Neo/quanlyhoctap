"""Finalize all grades in a class in one transaction."""

from dataclasses import dataclass, replace
from datetime import UTC, datetime
from decimal import Decimal
from typing import Protocol

from returns.result import Failure, Result, Success

from app.modules.course_class.api import CourseClass, CourseClassStatus, GradingStatus
from app.modules.enrollment.api import CourseResult, Enrollment
from app.modules.grading.domain.entities.grade import Grade
from app.modules.grading.domain.entities.grade_component import GradeComponent
from app.modules.grading.domain.types.grading_scale import (
    ATTENDANCE_COMPONENT,
    EXAM_COMPONENT,
    MAX_SCORE,
    letter_grade,
)
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)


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


@dataclass(frozen=True, slots=True)
class FinalizeGrades:
    course_class_id: str
    actor_id: str


class FinalizeGradesHandler:
    def __init__(self, gateway: GradeFinalizationGateway) -> None:
        self.gateway = gateway

    def handle(self, command: FinalizeGrades) -> Result[CourseClass, ResourceError]:
        course_class = self.gateway.get_class(command.course_class_id)
        if course_class is None:
            return Failure(ResourceNotFound("Course Class"))
        if course_class.grading_status == GradingStatus.FINALIZED:
            return Failure(ResourceConflict("Grades already finalized"))
        if course_class.status == CourseClassStatus.CANCELLED:
            return Failure(
                ResourceConflict("Cannot finalize grades for a cancelled class")
            )
        if course_class.status != CourseClassStatus.CLOSED:
            return Failure(
                ResourceConflict("Close the course class before finalizing grades")
            )
        if not self.gateway.lecturer_is_assigned(
            command.course_class_id, command.actor_id
        ):
            return Failure(
                ResourceConflict("Lecturer is not assigned to this course class")
            )

        components = self.gateway.components_for_class(command.course_class_id)
        if not components or sum((c.weight for c in components), Decimal(0)) != 100:
            return Failure(ResourceConflict("Grade component weights must total 100"))
        names = [component.name for component in components]
        if (
            names.count(ATTENDANCE_COMPONENT) != 1
            or names.count(EXAM_COMPONENT) != 1
            or len(components) < 3
        ):
            return Failure(
                ResourceConflict("Attendance, exam and at least one test are required")
            )
        if any(component.max_score != MAX_SCORE for component in components):
            return Failure(ResourceConflict("All grades must use the 10-point scale"))

        grades = {
            (g.enrollment_id, g.grade_component_id): g.score
            for g in self.gateway.grades_for_class(command.course_class_id)
        }
        results: dict[str, tuple[Decimal, str, CourseResult]] = {}
        enrollments = self.gateway.enrollments_for_class(command.course_class_id)
        if not enrollments:
            return Failure(
                ResourceConflict("Class has no active enrollments to finalize")
            )
        for enrollment in enrollments:
            total = Decimal(0)
            for component in components:
                score = grades.get((enrollment.id, component.id))
                if score is None:
                    return Failure(
                        ResourceConflict(
                            "Every enrollment must have all grade components"
                        )
                    )
                if not 0 <= score <= MAX_SCORE:
                    return Failure(ResourceConflict("Grade must be between 0 and 10"))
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
            finalized_by=command.actor_id,
            finalized_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
        )
        try:
            self.gateway.save_finalization(finalized, results)
        except StorageConflict:
            return Failure(
                ResourceConflict("Could not finalize grades due to concurrent changes")
            )
        return Success(finalized)
