"""Simple operations for teaching assignment."""

from app.modules.course_class.domain.entities.teaching_assignment import (
    TeachingAssignment,
)
from app.modules.course_class.domain.repositories.teaching_assignment_repository import (
    TeachingAssignmentRepository,
)


class ListTeachingAssignmentsUseCase:
    def __init__(self, repository: TeachingAssignmentRepository) -> None:
        self.repository = repository

    def execute(self, page: int, limit: int) -> tuple[list[TeachingAssignment], int]:
        return self.repository.list_page(page, limit), self.repository.count()
