from __future__ import annotations

from dataclasses import dataclass

from app.modules.course.domain.errors import CourseRuleViolation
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
        if not grade or len(grade) > 2:
            return Err(
                CourseRuleViolation("Minimum grade must contain 1 to 2 characters")
            )
        if self.course_id == self.prerequisite_course_id:
            return Err(CourseRuleViolation("A course cannot require itself"))
        return Ok(self)
