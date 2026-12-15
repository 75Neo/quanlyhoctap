from dataclasses import dataclass

from app.modules.academic.domain.entities import Semester
from app.modules.academic.domain.repositories import SemesterRepository
from app.modules.academic.domain.types import SemesterStatus
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListSemesters:
    page: int
    limit: int
    academic_year_id: str | None = None
    status: SemesterStatus | None = None
    search: str | None = None


class ListSemestersHandler:
    def __init__(self, semesters: SemesterRepository) -> None:
        self.semesters = semesters

    def handle(self, query: ListSemesters) -> Page[Semester]:
        filter_status = query.status.value if query.status is not None else None
        search = (query.search or "").strip()
        search_filter = {"search": search} if search else {}
        return Page(
            items=self.semesters.list_page(
                query.page,
                query.limit,
                query.academic_year_id,
                filter_status,
                **search_filter,
            ),
            total=self.semesters.count(
                query.academic_year_id, filter_status, **search_filter
            ),
        )
