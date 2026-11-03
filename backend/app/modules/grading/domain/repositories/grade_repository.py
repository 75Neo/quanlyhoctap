from typing import Protocol

from app.modules.grading.domain.entities.grade import Grade


class GradeRepository(Protocol):
    def get_by_enrollment_id_and_grade_component_id(
        self, enrollment_id: str, grade_component_id: str
    ) -> Grade | None: ...
    def list_page(
        self,
        page: int,
        limit: int,
        lecturer_id: str | None = None,
        course_class_id: str | None = None,
    ) -> list[Grade]: ...
    def count(
        self, lecturer_id: str | None = None, course_class_id: str | None = None
    ) -> int: ...
    def add(self, entity: Grade) -> Grade: ...
    def update(self, entity: Grade) -> Grade: ...
    def remove(self, entity: Grade) -> None: ...
