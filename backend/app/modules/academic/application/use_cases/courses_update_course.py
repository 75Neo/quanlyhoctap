from collections.abc import Callable

from app.modules.academic.application.contracts import UpdateCourseRequest
from app.modules.academic.application.use_cases.errors import (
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
from app.shared.result import Err, Ok, Result


class UpdateCourseUseCase:
    def __init__(
        self,
        courses: CourseRepository,
        usage: CourseUsageReader,
        is_referenced: Callable[[str], bool],
    ) -> None:
        self.courses = courses
        self.usage = usage
        self.is_referenced = is_referenced

    def execute(self, request: UpdateCourseRequest) -> Result[Course, CourseError]:
        existing = self.courses.get_by_id(request.id)
        if existing is None:
            return Err(CourseNotFound())
        revised = existing.revise(
            code=request.code,
            name=request.name,
            credits=request.credits,
            description=request.description,
            status=request.status,
        )
        return revised.map_error(lambda error: CourseConflict(str(error))).and_then(
            lambda updated: self._save(updated, existing)
        )

    def _save(self, updated: Course, existing: Course) -> Result[Course, CourseError]:
        if (
            updated.credits != existing.credits or updated.status != existing.status
        ) and (self.usage.uses_course(existing.id) or self.is_referenced(existing.id)):
            return Err(
                CourseConflict(
                    "Cannot change credits or status of a course referenced by curricula, classes or prerequisites"
                )
            )
        if updated.code != existing.code and self.courses.get_by_code(updated.code):
            return Err(CourseConflict("Course code already exists"))
        try:
            return Ok(self.courses.update(updated))
        except CourseStorageConflict:
            return Err(CourseConflict("Course conflicts with existing data"))
