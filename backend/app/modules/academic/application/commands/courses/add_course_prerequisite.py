from dataclasses import dataclass

from returns.pipeline import is_successful
from returns.result import Failure, Result, Success

from app.modules.academic.application.errors import (
    CourseConflict,
    CourseError,
    CourseNotFound,
)
from app.modules.academic.domain.entities import CoursePrerequisite
from app.modules.academic.domain.repositories import (
    CourseRepository,
    CourseStorageConflict,
)


@dataclass(frozen=True, slots=True)
class AddCoursePrerequisite:
    course_id: str
    prerequisite_id: str
    minimum_grade: str


class AddCoursePrerequisiteHandler:
    def __init__(self, courses: CourseRepository) -> None:
        self.courses = courses

    def handle(
        self, command: AddCoursePrerequisite
    ) -> Result[CoursePrerequisite, CourseError]:
        if (
            self.courses.get_by_id(command.course_id) is None
            or self.courses.get_by_id(command.prerequisite_id) is None
        ):
            return Failure(CourseNotFound())
        checked = CoursePrerequisite(
            command.course_id, command.prerequisite_id, command.minimum_grade
        ).validate()
        if not is_successful(checked):
            return Failure(CourseConflict(str(checked.failure())))
        return self._save(checked.unwrap())

    def _save(
        self, prerequisite: CoursePrerequisite
    ) -> Result[CoursePrerequisite, CourseError]:
        course_id = prerequisite.course_id
        prerequisite_id = prerequisite.prerequisite_course_id
        if self.courses.get_prerequisite(course_id, prerequisite_id) is not None:
            return Failure(CourseConflict("Course prerequisite already exists"))

        # Follow transitive dependencies to reject cycles (A -> B -> ... -> A).
        pending = [prerequisite_id]
        seen: set[str] = set()
        while pending:
            current = pending.pop()
            if current == course_id:
                return Failure(
                    CourseConflict("Course prerequisites cannot form a cycle")
                )
            if current in seen:
                continue
            seen.add(current)
            pending.extend(
                item.prerequisite_course_id
                for item in self.courses.list_prerequisites(current)
            )

        try:
            return Success(self.courses.add_prerequisite(prerequisite))
        except CourseStorageConflict:
            return Failure(
                CourseConflict("Course prerequisite conflicts with existing data")
            )
