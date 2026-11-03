"""Simple operations for enrollment."""

from dataclasses import dataclass

from app.modules.enrollment.domain.entities.enrollment import Enrollment
from app.modules.enrollment.domain.repositories.enrollment_repository import (
    EnrollmentRepository,
)
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListEnrollments:
    page: int
    limit: int
    course_class_id: str | None = None


class ListEnrollmentsHandler:
    def __init__(self, repository: EnrollmentRepository) -> None:
        self.repository = repository

    def handle(self, query: ListEnrollments) -> Page[Enrollment]:
        return Page(
            items=self.repository.list_page(
                query.page, query.limit, query.course_class_id
            ),
            total=self.repository.count(query.course_class_id),
        )

    def execute_student(
        self, student_id: str, page: int, limit: int
    ) -> tuple[list[Enrollment], int]:
        return (
            self.repository.list_student_page(student_id, page, limit),
            self.repository.count_student(student_id),
        )
