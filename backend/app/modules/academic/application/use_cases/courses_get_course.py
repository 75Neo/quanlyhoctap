from app.modules.academic.application.use_cases.errors import CourseNotFound
from app.modules.academic.domain.entities import Course
from app.modules.academic.domain.repositories import CourseRepository
from app.shared.result import Err, Ok, Result


class GetCourseUseCase:
    def __init__(self, courses: CourseRepository) -> None:
        self.courses = courses

    def execute(self, id: str) -> Result[Course, CourseNotFound]:
        course = self.courses.get_by_id(id)
        return Ok(course) if course is not None else Err(CourseNotFound())
