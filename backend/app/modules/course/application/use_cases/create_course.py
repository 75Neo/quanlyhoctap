from datetime import UTC, datetime
from uuid import uuid4

from app.modules.course.application.dto import CreateCourseRequest
from app.modules.course.application.errors import CourseConflict, CourseError
from app.modules.course.domain.entities import Course
from app.modules.course.domain.enums import CourseStatus
from app.modules.course.domain.errors import CourseRuleViolation
from app.modules.course.domain.repositories import (
    CourseRepository,
    CourseStorageConflict,
)
from app.shared.result import Err, Ok, Result


class CreateCourseUseCase:
    def __init__(self, courses: CourseRepository) -> None:
        self.courses = courses

    def execute(self, request: CreateCourseRequest) -> Result[Course, CourseError]:
        now = datetime.now(UTC)
        try:
            course = Course(
                id=str(uuid4()),
                code=request.code,
                name=request.name,
                credits=request.credits,
                description=request.description,
                status=CourseStatus.ACTIVE,
                created_at=now,
                updated_at=now,
            )
        except CourseRuleViolation as error:
            return Err(CourseConflict(str(error)))
        if self.courses.get_by_code(course.code) is not None:
            return Err(CourseConflict("Course code already exists"))
        try:
            return Ok(self.courses.add(course))
        except CourseStorageConflict:
            return Err(CourseConflict("Course conflicts with existing data"))
