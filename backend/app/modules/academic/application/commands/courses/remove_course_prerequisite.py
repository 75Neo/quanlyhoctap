from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.academic.application.errors import CourseError, CourseNotFound
from app.modules.academic.domain.repositories import (
    CourseRepository,
)


@dataclass(frozen=True, slots=True)
class RemoveCoursePrerequisite:
    course_id: str
    prerequisite_id: str


class RemoveCoursePrerequisiteHandler:
    def __init__(self, courses: CourseRepository) -> None:
        self.courses = courses

    def handle(self, command: RemoveCoursePrerequisite) -> Result[None, CourseError]:
        prerequisite = self.courses.get_prerequisite(
            command.course_id, command.prerequisite_id
        )
        if prerequisite is None:
            return Failure(CourseNotFound("Course prerequisite"))
        self.courses.remove_prerequisite(prerequisite)
        return Success(None)
