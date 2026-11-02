from collections.abc import Callable
from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.academic.application.errors import (
    CourseConflict,
    CourseError,
    CourseNotFound,
)
from app.modules.academic.domain.repositories import (
    CourseRepository,
    CourseStorageConflict,
    CourseUsageReader,
)


@dataclass(frozen=True, slots=True)
class DeleteCourse:
    id: str


class DeleteCourseHandler:
    def __init__(
        self,
        courses: CourseRepository,
        usage: CourseUsageReader,
        is_referenced: Callable[[str], bool],
    ) -> None:
        self.courses = courses
        self.usage = usage
        self.is_referenced = is_referenced

    def handle(self, command: DeleteCourse) -> Result[None, CourseError]:
        course = self.courses.get_by_id(command.id)
        if course is None:
            return Failure(CourseNotFound())
        if self.usage.uses_course(command.id) or self.is_referenced(command.id):
            return Failure(
                CourseConflict(
                    "Course is referenced by curricula, classes or prerequisites"
                )
            )
        try:
            self.courses.remove(course)
            return Success(None)
        except CourseStorageConflict:
            return Failure(CourseConflict("Course is referenced by other records"))
