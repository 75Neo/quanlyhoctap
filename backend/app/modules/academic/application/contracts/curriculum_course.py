from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CurriculumCourseRequest:
    curriculum_id: str
    course_id: str
    recommended_semester: int
    is_required: bool
    course_group: str = ""
