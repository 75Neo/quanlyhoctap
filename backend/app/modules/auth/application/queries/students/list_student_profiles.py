"""Simple operations for student."""

from dataclasses import dataclass

from app.modules.auth.domain.entities import Student
from app.modules.auth.domain.repositories.profile_repositories import (
    StudentProfileRepository,
)
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListStudentProfiles:
    page: int
    limit: int


class ListStudentProfilesHandler:
    def __init__(self, repository: StudentProfileRepository) -> None:
        self.repository = repository

    def handle(self, query: ListStudentProfiles) -> Page[Student]:
        return Page(
            items=self.repository.list_page(query.page, query.limit),
            total=self.repository.count(),
        )
