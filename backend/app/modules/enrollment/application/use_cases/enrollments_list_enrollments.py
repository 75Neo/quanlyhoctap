"""Simple operations for enrollment."""

from app.modules.enrollment.domain.entities.enrollment import Enrollment
from app.modules.enrollment.domain.repositories.enrollment_repository import (
    EnrollmentRepository,
)


class ListEnrollmentsUseCase:
    def __init__(self, repository: EnrollmentRepository) -> None:
        self.repository = repository

    def execute(self, page: int, limit: int) -> tuple[list[Enrollment], int]:
        return self.repository.list_page(page, limit), self.repository.count()

    def execute_student(
        self, student_id: str, page: int, limit: int
    ) -> tuple[list[Enrollment], int]:
        return (
            self.repository.list_student_page(student_id, page, limit),
            self.repository.count_student(student_id),
        )
