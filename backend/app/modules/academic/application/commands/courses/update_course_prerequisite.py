from dataclasses import dataclass

from returns.result import Failure, Result

from app.modules.academic.application.errors import (
    CourseConflict,
    CourseError,
    CourseNotFound,
)
from app.modules.academic.domain.entities import CoursePrerequisite
from app.modules.academic.domain.repositories import (
    CourseRepository,
)


@dataclass(frozen=True, slots=True)
class UpdateCoursePrerequisite:
    course_id: str
    prerequisite_id: str
    minimum_grade: str


class UpdateCoursePrerequisiteHandler:
    def __init__(self, courses: CourseRepository) -> None:
        self.courses = courses

    def handle(
        self, command: UpdateCoursePrerequisite
    ) -> Result[CoursePrerequisite, CourseError]:
        if (
            self.courses.get_prerequisite(command.course_id, command.prerequisite_id)
            is None
        ):
            return Failure(CourseNotFound("Course prerequisite"))
        checked = CoursePrerequisite(
            command.course_id, command.prerequisite_id, command.minimum_grade
        ).validate()
        return checked.alt(lambda error: CourseConflict(str(error))).map(
            self.courses.update_prerequisite
        )
