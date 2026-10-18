"""Simple operations for grade component."""

from app.modules.grading.domain.entities.grade_component import GradeComponent
from app.modules.grading.domain.repositories.grade_component_repository import (
    GradeComponentRepository,
)


class ListGradeComponentsUseCase:
    def __init__(self, repository: GradeComponentRepository) -> None:
        self.repository = repository

    def execute(
        self, page: int, limit: int, course_class_id: str | None = None
    ) -> tuple[list[GradeComponent], int]:
        return (
            self.repository.list_page(page, limit, course_class_id),
            self.repository.count(course_class_id),
        )
