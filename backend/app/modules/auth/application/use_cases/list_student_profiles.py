"""Simple operations for student."""

from app.modules.auth.domain.entities import Student
from app.modules.auth.domain.repositories.profile_repositories import (
    StudentProfileRepository,
)


class ListStudentProfilesUseCase:
    def __init__(self, repository: StudentProfileRepository) -> None:
        self.repository = repository

    def execute(self, page: int, limit: int) -> tuple[list[Student], int]:
        return self.repository.list_page(page, limit), self.repository.count()
