from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import uuid4

from returns.pipeline import is_successful
from returns.result import Failure, Result, Success

from app.modules.academic.application.errors import CourseConflict, CourseError
from app.modules.academic.domain.entities import Course
from app.modules.academic.domain.repositories import (
    CourseRepository,
    CourseStorageConflict,
)
from app.modules.academic.domain.types import CourseStatus


@dataclass(frozen=True, slots=True)
class CreateCourse:
    code: str
    name: str
    credits: int
    description: str = ""


class CreateCourseHandler:
    def __init__(self, courses: CourseRepository) -> None:
        self.courses = courses

    def handle(self, command: CreateCourse) -> Result[Course, CourseError]:
        now = datetime.now(UTC)
        created = Course(
            id=str(uuid4()),
            code=command.code,
            name=command.name,
            credits=command.credits,
            description=command.description,
            status=CourseStatus.ACTIVE,
            created_at=now,
            updated_at=now,
        ).validate()
        if not is_successful(created):
            return Failure(CourseConflict(str(created.failure())))
        return self._save(created.unwrap())

    def _save(self, course: Course) -> Result[Course, CourseError]:
        if self.courses.get_by_code(course.code) is not None:
            return Failure(CourseConflict("Course code already exists"))
        try:
            return Success(self.courses.add(course))
        except CourseStorageConflict:
            return Failure(CourseConflict("Course conflicts with existing data"))
