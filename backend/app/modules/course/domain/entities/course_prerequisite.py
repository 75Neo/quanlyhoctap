from dataclasses import dataclass

from app.modules.course.domain.errors import CourseRuleViolation


@dataclass(frozen=True, slots=True)
class CoursePrerequisite:
    course_id: str
    prerequisite_course_id: str
    minimum_grade: str

    def __post_init__(self) -> None:
        grade = self.minimum_grade.strip().upper()
        if not grade or len(grade) > 2:
            raise CourseRuleViolation("Minimum grade must contain 1 to 2 characters")
        if self.course_id == self.prerequisite_course_id:
            raise CourseRuleViolation("A course cannot require itself")
        object.__setattr__(self, "minimum_grade", grade)
