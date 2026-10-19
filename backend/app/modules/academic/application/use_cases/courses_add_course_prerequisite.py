from app.modules.academic.application.use_cases.errors import (
    CourseConflict,
    CourseError,
    CourseNotFound,
)
from app.modules.academic.domain.entities import CoursePrerequisite
from app.modules.academic.domain.repositories import (
    CourseRepository,
    CourseStorageConflict,
)
from app.shared.result import Err, Ok, Result


class AddCoursePrerequisiteUseCase:
    def __init__(self, courses: CourseRepository) -> None:
        self.courses = courses

    def execute(
        self, course_id: str, prerequisite_id: str, minimum_grade: str
    ) -> Result[CoursePrerequisite, CourseError]:
        if (
            self.courses.get_by_id(course_id) is None
            or self.courses.get_by_id(prerequisite_id) is None
        ):
            return Err(CourseNotFound())
        checked = CoursePrerequisite(
            course_id, prerequisite_id, minimum_grade
        ).validate()
        return checked.map_error(lambda error: CourseConflict(str(error))).and_then(
            self._save
        )

    def _save(
        self, prerequisite: CoursePrerequisite
    ) -> Result[CoursePrerequisite, CourseError]:
        course_id = prerequisite.course_id
        prerequisite_id = prerequisite.prerequisite_course_id
        if self.courses.get_prerequisite(course_id, prerequisite_id) is not None:
            return Err(CourseConflict("Course prerequisite already exists"))

        # Follow transitive dependencies to reject cycles (A -> B -> ... -> A).
        pending = [prerequisite_id]
        seen: set[str] = set()
        while pending:
            current = pending.pop()
            if current == course_id:
                return Err(CourseConflict("Course prerequisites cannot form a cycle"))
            if current in seen:
                continue
            seen.add(current)
            pending.extend(
                item.prerequisite_course_id
                for item in self.courses.list_prerequisites(current)
            )

        try:
            return Ok(self.courses.add_prerequisite(prerequisite))
        except CourseStorageConflict:
            return Err(
                CourseConflict("Course prerequisite conflicts with existing data")
            )
