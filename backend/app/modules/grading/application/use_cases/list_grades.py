"""Simple operations for grade."""

from app.modules.grading.domain.entities.grade import Grade
from app.modules.grading.domain.repositories.grade_repository import GradeRepository


class ListGradesUseCase:
    def __init__(self, repository: GradeRepository) -> None:
        self.repository = repository

    def execute(
        self, page: int, limit: int, lecturer_id: str | None = None
    ) -> tuple[list[Grade], int]:
        return (
            self.repository.list_page(page, limit, lecturer_id),
            self.repository.count(lecturer_id),
        )
