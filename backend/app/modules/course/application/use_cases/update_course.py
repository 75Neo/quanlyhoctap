from app.modules.course.application.dto import UpdateCourseRequest
from app.modules.course.application.errors import (
    CourseConflict,
    CourseError,
    CourseNotFound,
)
from app.modules.course.domain.entities import Course
from app.modules.course.domain.errors import CourseRuleViolation
from app.modules.course.domain.repositories import (
    CourseRepository,
    CourseStorageConflict,
)
from app.shared.result import Err, Ok, Result


class UpdateCourseUseCase:
    def __init__(self, courses: CourseRepository) -> None:
        self.courses = courses

    def execute(self, request: UpdateCourseRequest) -> Result[Course, CourseError]:
        existing = self.courses.get_by_id(request.id)
        if existing is None:
            return Err(CourseNotFound())
        try:
            updated = existing.revise(
                code=request.code,
                name=request.name,
                credits=request.credits,
                description=request.description,
                status=request.status,
            )
        except CourseRuleViolation as error:
            return Err(CourseConflict(str(error)))
        if updated.code != existing.code and self.courses.get_by_code(updated.code):
            return Err(CourseConflict("Course code already exists"))
        try:
            return Ok(self.courses.update(updated))
        except CourseStorageConflict:
            return Err(CourseConflict("Course conflicts with existing data"))
