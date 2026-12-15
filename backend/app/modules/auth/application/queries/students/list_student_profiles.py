"""Simple operations for student."""

from dataclasses import dataclass

from app.modules.auth.domain.entities import Student
from app.modules.auth.domain.repositories.profile_repositories import (
    StudentProfileRepository,
)
from app.modules.auth.domain.types import StudentStatus
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListStudentProfiles:
    page: int
    limit: int
    search: str | None = None
    status: StudentStatus | None = None
    search_accounts: bool = False


class ListStudentProfilesHandler:
    def __init__(self, repository: StudentProfileRepository) -> None:
        self.repository = repository

    def handle(self, query: ListStudentProfiles) -> Page[Student]:
        return Page(
            items=self.repository.list_page(
                query.page,
                query.limit,
                search=query.search,
                status=query.status,
                search_accounts=query.search_accounts,
            ),
            total=self.repository.count(
                search=query.search,
                status=query.status,
                search_accounts=query.search_accounts,
            ),
        )
