from collections.abc import Sequence
from typing import Protocol

from app.modules.course_class.domain.entities.class_schedule import ClassSchedule
from app.modules.course_class.domain.entities.course_class import CourseClass


class CourseClassRepository(Protocol):
    def get_by_id(self, id: str) -> CourseClass | None: ...
    def list_page(
        self,
        page: int,
        limit: int,
        course_id: str | None = None,
        semester_id: str | None = None,
        status: str | None = None,
        search: str | None = None,
    ) -> list[CourseClass]: ...
    def count(
        self,
        course_id: str | None = None,
        semester_id: str | None = None,
        status: str | None = None,
        search: str | None = None,
    ) -> int: ...
    def add(self, entity: CourseClass) -> CourseClass: ...
    def add_with_schedules(
        self, entity: CourseClass, schedules: Sequence[ClassSchedule]
    ) -> CourseClass: ...
    def update(self, entity: CourseClass) -> CourseClass: ...
    def remove(self, entity: CourseClass) -> None: ...
