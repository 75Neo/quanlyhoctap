from app.modules.academic.application.use_cases.errors import (
    CourseConflict,
    CourseError,
    CourseNotFound,
)
from app.modules.academic.domain.entities import CoursePrerequisite
from app.modules.academic.domain.repositories import (
    CourseRepository,
)
from app.shared.result import Err, Result


class UpdateCoursePrerequisiteUseCase:
    def __init__(self, courses: CourseRepository) -> None:
        self.courses = courses

    def execute(
        self, course_id: str, prerequisite_id: str, minimum_grade: str
    ) -> Result[CoursePrerequisite, CourseError]:
        if self.courses.get_prerequisite(course_id, prerequisite_id) is None:
            return Err(CourseNotFound("Course prerequisite"))
        checked = CoursePrerequisite(
            course_id, prerequisite_id, minimum_grade
        ).validate()
        return checked.map_error(lambda error: CourseConflict(str(error))).map(
            self.courses.update_prerequisite
        )
