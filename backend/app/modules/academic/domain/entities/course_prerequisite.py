from __future__ import annotations

from dataclasses import dataclass

from app.modules.academic.domain.entities.errors import CourseRuleViolation
from app.shared.result import Err, Ok, Result


@dataclass(frozen=True, slots=True)
class CoursePrerequisite:
    course_id: str
    prerequisite_course_id: str
    minimum_grade: str

    def __post_init__(self) -> None:
        grade = self.minimum_grade.strip().upper()
        object.__setattr__(self, "minimum_grade", grade)

    def validate(self) -> Result[CoursePrerequisite, CourseRuleViolation]:
        grade = self.minimum_grade
        if grade not in {"A", "B", "C", "D", "F"}:
            return Err(CourseRuleViolation("Minimum grade must be A, B, C, D or F"))
        if self.course_id == self.prerequisite_course_id:
            return Err(CourseRuleViolation("A course cannot require itself"))
        return Ok(self)
