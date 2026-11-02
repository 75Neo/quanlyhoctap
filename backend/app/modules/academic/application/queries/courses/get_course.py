from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.academic.application.errors import CourseNotFound
from app.modules.academic.domain.entities import Course
from app.modules.academic.domain.repositories import CourseRepository


@dataclass(frozen=True, slots=True)
class GetCourse:
    id: str


class GetCourseHandler:
    def __init__(self, courses: CourseRepository) -> None:
        self.courses = courses

    def handle(self, query: GetCourse) -> Result[Course, CourseNotFound]:
        course = self.courses.get_by_id(query.id)
        return Success(course) if course is not None else Failure(CourseNotFound())
