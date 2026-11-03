from typing import Protocol

from app.modules.course_class.domain.entities.teaching_assignment import (
    TeachingAssignment,
)


class TeachingAssignmentRepository(Protocol):
    def get_by_course_class_id_and_lecturer_id(
        self, course_class_id: str, lecturer_id: str
    ) -> TeachingAssignment | None: ...
    def list_page(
        self,
        page: int,
        limit: int,
        course_class_id: str | None = None,
        lecturer_id: str | None = None,
    ) -> list[TeachingAssignment]: ...
    def count(
        self, course_class_id: str | None = None, lecturer_id: str | None = None
    ) -> int: ...
    def add(self, entity: TeachingAssignment) -> TeachingAssignment: ...
    def update(self, entity: TeachingAssignment) -> TeachingAssignment: ...
    def remove(self, entity: TeachingAssignment) -> None: ...
