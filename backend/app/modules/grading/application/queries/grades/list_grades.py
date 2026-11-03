"""Simple operations for grade."""

from dataclasses import dataclass

from app.modules.grading.domain.entities.grade import Grade
from app.modules.grading.domain.repositories.grade_repository import GradeRepository
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListGrades:
    page: int
    limit: int
    lecturer_id: str | None = None
    course_class_id: str | None = None


class ListGradesHandler:
    def __init__(self, repository: GradeRepository) -> None:
        self.repository = repository

    def handle(self, query: ListGrades) -> Page[Grade]:
        return Page(
            items=self.repository.list_page(
                query.page, query.limit, query.lecturer_id, query.course_class_id
            ),
            total=self.repository.count(query.lecturer_id, query.course_class_id),
        )
