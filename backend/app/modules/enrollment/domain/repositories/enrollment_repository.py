from typing import Protocol

from app.modules.enrollment.domain.entities.enrollment import Enrollment
from app.modules.enrollment.domain.types import EnrollmentStatus


class EnrollmentRepository(Protocol):
    def get_by_id(self, id: str) -> Enrollment | None: ...
    def get_by_student_and_class(
        self, student_id: str, course_class_id: str
    ) -> Enrollment | None: ...
    def list_page(
        self,
        page: int,
        limit: int,
        course_class_id: str | None = None,
        status: EnrollmentStatus | None = None,
        search: str | None = None,
    ) -> list[Enrollment]: ...
    def count(
        self,
        course_class_id: str | None = None,
        status: EnrollmentStatus | None = None,
        search: str | None = None,
    ) -> int: ...
    def list_student_page(
        self, student_id: str, page: int, limit: int
    ) -> list[Enrollment]: ...
    def count_student(self, student_id: str) -> int: ...
    def add(self, entity: Enrollment) -> Enrollment: ...
    def update(self, entity: Enrollment) -> Enrollment: ...
    def remove(self, entity: Enrollment) -> None: ...
