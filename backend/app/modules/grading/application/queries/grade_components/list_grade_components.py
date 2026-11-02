"""Simple operations for grade component."""

from dataclasses import dataclass

from app.modules.grading.domain.entities.grade_component import GradeComponent
from app.modules.grading.domain.repositories.grade_component_repository import (
    GradeComponentRepository,
)
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListGradeComponents:
    page: int
    limit: int
    course_class_id: str | None = None


class ListGradeComponentsHandler:
    def __init__(self, repository: GradeComponentRepository) -> None:
        self.repository = repository

    def handle(self, query: ListGradeComponents) -> Page[GradeComponent]:
        return Page(
            items=self.repository.list_page(
                query.page, query.limit, query.course_class_id
            ),
            total=self.repository.count(query.course_class_id),
        )
