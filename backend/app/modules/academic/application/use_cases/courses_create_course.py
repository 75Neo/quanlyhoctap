from datetime import UTC, datetime
from uuid import uuid4

from app.modules.academic.application.contracts import CreateCourseRequest
from app.modules.academic.application.use_cases.errors import (
    CourseConflict,
    CourseError,
)
from app.modules.academic.domain.entities import Course
from app.modules.academic.domain.repositories import (
    CourseRepository,
    CourseStorageConflict,
)
from app.modules.academic.domain.types import CourseStatus
from app.shared.result import Err, Ok, Result


class CreateCourseUseCase:
    def __init__(self, courses: CourseRepository) -> None:
        self.courses = courses

    def execute(self, request: CreateCourseRequest) -> Result[Course, CourseError]:
        now = datetime.now(UTC)
        created = Course(
            id=str(uuid4()),
            code=request.code,
            name=request.name,
            credits=request.credits,
            description=request.description,
            status=CourseStatus.ACTIVE,
            created_at=now,
            updated_at=now,
        ).validate()
        return created.map_error(lambda error: CourseConflict(str(error))).and_then(
            self._save
        )

    def _save(self, course: Course) -> Result[Course, CourseError]:
        if self.courses.get_by_code(course.code) is not None:
            return Err(CourseConflict("Course code already exists"))
        try:
            return Ok(self.courses.add(course))
        except CourseStorageConflict:
            return Err(CourseConflict("Course conflicts with existing data"))
