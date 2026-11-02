from collections.abc import Callable
from dataclasses import dataclass

from returns.pipeline import is_successful
from returns.result import Failure, Result, Success

from app.modules.academic.application.errors import (
    CourseConflict,
    CourseError,
    CourseNotFound,
)
from app.modules.academic.domain.entities import Course
from app.modules.academic.domain.repositories import (
    CourseRepository,
    CourseStorageConflict,
    CourseUsageReader,
)
from app.modules.academic.domain.types import CourseStatus


@dataclass(frozen=True, slots=True)
class UpdateCourse:
    id: str
    code: str | None = None
    name: str | None = None
    credits: int | None = None
    description: str | None = None
    status: CourseStatus | None = None


class UpdateCourseHandler:
    def __init__(
        self,
        courses: CourseRepository,
        usage: CourseUsageReader,
        is_referenced: Callable[[str], bool],
    ) -> None:
        self.courses = courses
        self.usage = usage
        self.is_referenced = is_referenced

    def handle(self, command: UpdateCourse) -> Result[Course, CourseError]:
        existing = self.courses.get_by_id(command.id)
        if existing is None:
            return Failure(CourseNotFound())
        revised = existing.revise(
            code=command.code,
            name=command.name,
            credits=command.credits,
            description=command.description,
            status=command.status,
        )
        if not is_successful(revised):
            return Failure(CourseConflict(str(revised.failure())))
        return self._save(revised.unwrap(), existing)

    def _save(self, updated: Course, existing: Course) -> Result[Course, CourseError]:
        if (
            updated.credits != existing.credits or updated.status != existing.status
        ) and (self.usage.uses_course(existing.id) or self.is_referenced(existing.id)):
            return Failure(
                CourseConflict(
                    "Cannot change credits or status of a course referenced by curricula, classes or prerequisites"
                )
            )
        if updated.code != existing.code and self.courses.get_by_code(updated.code):
            return Failure(CourseConflict("Course code already exists"))
        try:
            return Success(self.courses.update(updated))
        except CourseStorageConflict:
            return Failure(CourseConflict("Course conflicts with existing data"))
