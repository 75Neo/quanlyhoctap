from app.modules.academic.application.use_cases.errors import (
    CourseError,
    CourseNotFound,
)
from app.modules.academic.domain.entities import CoursePrerequisite
from app.modules.academic.domain.repositories import (
    CourseRepository,
)
from app.shared.result import Err, Ok, Result


class ListCoursePrerequisitesUseCase:
    def __init__(self, courses: CourseRepository) -> None:
        self.courses = courses

    def execute(self, course_id: str) -> Result[list[CoursePrerequisite], CourseError]:
        if self.courses.get_by_id(course_id) is None:
            return Err(CourseNotFound())
        return Ok(self.courses.list_prerequisites(course_id))
