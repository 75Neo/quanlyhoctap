from dataclasses import dataclass

from app.modules.curriculum.domain.errors import CurriculumRuleViolation


@dataclass(frozen=True, slots=True)
class CurriculumCourse:
    curriculum_id: str
    course_id: str
    recommended_semester: int
    is_required: bool
    course_group: str = ""

    def __post_init__(self) -> None:
        if not 1 <= self.recommended_semester <= 32767:
            raise CurriculumRuleViolation("Recommended semester must be positive")
        group = self.course_group.strip()
        if len(group) > 50:
            raise CurriculumRuleViolation("Course group cannot exceed 50 characters")
        object.__setattr__(self, "course_group", group)
