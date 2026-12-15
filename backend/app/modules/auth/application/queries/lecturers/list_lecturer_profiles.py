"""Simple operations for lecturer."""

from dataclasses import dataclass

from app.modules.auth.domain.entities import Lecturer
from app.modules.auth.domain.repositories.profile_repositories import (
    LecturerProfileRepository,
)
from app.modules.auth.domain.types import LecturerStatus
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListLecturerProfiles:
    page: int
    limit: int
    search: str | None = None
    status: LecturerStatus | None = None
    search_accounts: bool = False


class ListLecturerProfilesHandler:
    def __init__(self, repository: LecturerProfileRepository) -> None:
        self.repository = repository

    def handle(self, query: ListLecturerProfiles) -> Page[Lecturer]:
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
