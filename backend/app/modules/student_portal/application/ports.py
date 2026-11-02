"""Read side the student portal queries depend on."""

from datetime import date
from typing import Protocol
from uuid import UUID


class StudentPortalReader(Protocol):
    """Raises LookupError for missing records and PermissionError for foreign classes."""

    def enrollments(
        self, student_id: str, semester_id: UUID | None = None
    ) -> list[dict]: ...

    def grade_components(
        self, enrollment_id: str, course_class_id: str
    ) -> list[dict]: ...

    def curriculum(self, student_id: str) -> tuple[dict, list[dict]]: ...

    def events(
        self, actor_id: str, teaching: bool, start: date, end: date, exams: bool
    ) -> list[dict]: ...

    def roster(self, class_id: UUID, actor_id: str, privileged: bool) -> list[dict]: ...
