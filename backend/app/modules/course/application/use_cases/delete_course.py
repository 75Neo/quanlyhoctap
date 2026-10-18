from app.modules.course.application.errors import (
    CourseConflict,
    CourseError,
    CourseNotFound,
)
from app.modules.course.domain.repositories import (
    CourseRepository,
    CourseStorageConflict,
)
from app.shared.result import Err, Ok, Result


class DeleteCourseUseCase:
    def __init__(self, courses: CourseRepository) -> None:
        self.courses = courses

    def execute(self, id: str) -> Result[None, CourseError]:
        course = self.courses.get_by_id(id)
        if course is None:
            return Err(CourseNotFound())
        try:
            self.courses.remove(course)
            return Ok(None)
        except CourseStorageConflict:
            return Err(CourseConflict("Course is referenced by other records"))
