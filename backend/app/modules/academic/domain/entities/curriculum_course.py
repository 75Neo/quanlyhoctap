from __future__ import annotations

from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.academic.domain.entities.errors import CurriculumRuleViolation


@dataclass(frozen=True, slots=True)
class CurriculumCourse:
    curriculum_id: str
    course_id: str
    recommended_semester: int
    is_required: bool
    course_group: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(self, "course_group", self.course_group.strip())

    def validate(self) -> Result[CurriculumCourse, CurriculumRuleViolation]:
        if not 1 <= self.recommended_semester <= 32767:
            return Failure(
                CurriculumRuleViolation("Recommended semester must be positive")
            )
        if len(self.course_group) > 50:
            return Failure(
                CurriculumRuleViolation("Course group cannot exceed 50 characters")
            )
        return Success(self)
