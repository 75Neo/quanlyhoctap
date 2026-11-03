"""Simple operations for teaching assignment."""

from dataclasses import dataclass

from app.modules.course_class.domain.entities.teaching_assignment import (
    TeachingAssignment,
)
from app.modules.course_class.domain.repositories.teaching_assignment_repository import (
    TeachingAssignmentRepository,
)
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListTeachingAssignments:
    page: int
    limit: int
    course_class_id: str | None = None
    lecturer_id: str | None = None


class ListTeachingAssignmentsHandler:
    def __init__(self, repository: TeachingAssignmentRepository) -> None:
        self.repository = repository

    def handle(self, query: ListTeachingAssignments) -> Page[TeachingAssignment]:
        return Page(
            items=self.repository.list_page(
                query.page, query.limit, query.course_class_id, query.lecturer_id
            ),
            total=self.repository.count(query.course_class_id, query.lecturer_id),
        )
