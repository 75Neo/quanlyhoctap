from collections.abc import Callable

from app.modules.academic.application.use_cases.errors import (
    CourseConflict,
    CourseError,
    CourseNotFound,
)
from app.modules.academic.domain.repositories import (
    CourseRepository,
    CourseStorageConflict,
    CourseUsageReader,
)
from app.shared.result import Err, Ok, Result


class DeleteCourseUseCase:
    def __init__(
        self,
        courses: CourseRepository,
        usage: CourseUsageReader,
        is_referenced: Callable[[str], bool],
    ) -> None:
        self.courses = courses
        self.usage = usage
        self.is_referenced = is_referenced

    def execute(self, id: str) -> Result[None, CourseError]:
        course = self.courses.get_by_id(id)
        if course is None:
            return Err(CourseNotFound())
        if self.usage.uses_course(id) or self.is_referenced(id):
            return Err(
                CourseConflict(
                    "Course is referenced by curricula, classes or prerequisites"
                )
            )
        try:
            self.courses.remove(course)
            return Ok(None)
        except CourseStorageConflict:
            return Err(CourseConflict("Course is referenced by other records"))
