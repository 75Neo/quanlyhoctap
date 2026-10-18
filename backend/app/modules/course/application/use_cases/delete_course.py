from app.modules.course.application.errors import (
    CourseConflict,
    CourseError,
    CourseNotFound,
)
from app.modules.course.domain.repositories import (
    CourseRepository,
    CourseStorageConflict,
    CourseUsageReader,
)
from app.shared.result import Err, Ok, Result


class DeleteCourseUseCase:
    def __init__(self, courses: CourseRepository, usage: CourseUsageReader) -> None:
        self.courses = courses
        self.usage = usage

    def execute(self, id: str) -> Result[None, CourseError]:
        course = self.courses.get_by_id(id)
        if course is None:
            return Err(CourseNotFound())
        if self.usage.uses_course(id):
            return Err(CourseConflict("Course is included in a curriculum"))
        try:
            self.courses.remove(course)
            return Ok(None)
        except CourseStorageConflict:
            return Err(CourseConflict("Course is referenced by other records"))
