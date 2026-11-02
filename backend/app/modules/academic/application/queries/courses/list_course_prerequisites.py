from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.academic.application.errors import CourseError, CourseNotFound
from app.modules.academic.domain.entities import CoursePrerequisite
from app.modules.academic.domain.repositories import (
    CourseRepository,
)


@dataclass(frozen=True, slots=True)
class ListCoursePrerequisites:
    course_id: str


class ListCoursePrerequisitesHandler:
    def __init__(self, courses: CourseRepository) -> None:
        self.courses = courses

    def handle(
        self, query: ListCoursePrerequisites
    ) -> Result[list[CoursePrerequisite], CourseError]:
        if self.courses.get_by_id(query.course_id) is None:
            return Failure(CourseNotFound())
        return Success(self.courses.list_prerequisites(query.course_id))
