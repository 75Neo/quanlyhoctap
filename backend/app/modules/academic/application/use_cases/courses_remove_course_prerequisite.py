from app.modules.academic.application.use_cases.errors import (
    CourseError,
    CourseNotFound,
)
from app.modules.academic.domain.repositories import (
    CourseRepository,
)
from app.shared.result import Err, Ok, Result


class RemoveCoursePrerequisiteUseCase:
    def __init__(self, courses: CourseRepository) -> None:
        self.courses = courses

    def execute(
        self, course_id: str, prerequisite_id: str
    ) -> Result[None, CourseError]:
        prerequisite = self.courses.get_prerequisite(course_id, prerequisite_id)
        if prerequisite is None:
            return Err(CourseNotFound("Course prerequisite"))
        self.courses.remove_prerequisite(prerequisite)
        return Ok(None)
