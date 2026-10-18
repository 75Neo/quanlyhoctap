"""Simple operations for lecturer."""

from app.modules.auth.domain.entities import Lecturer
from app.modules.auth.domain.repositories.profile_repositories import (
    LecturerProfileRepository,
)


class ListLecturerProfilesUseCase:
    def __init__(self, repository: LecturerProfileRepository) -> None:
        self.repository = repository

    def execute(self, page: int, limit: int) -> tuple[list[Lecturer], int]:
        return self.repository.list_page(page, limit), self.repository.count()
