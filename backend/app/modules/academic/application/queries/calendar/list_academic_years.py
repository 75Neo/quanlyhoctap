from dataclasses import dataclass

from app.modules.academic.domain.entities import AcademicYear
from app.modules.academic.domain.repositories import AcademicYearRepository
from app.modules.academic.domain.types import AcademicYearStatus
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListAcademicYears:
    page: int
    limit: int
    status: AcademicYearStatus | None = None
    search: str | None = None


class ListAcademicYearsHandler:
    def __init__(self, years: AcademicYearRepository) -> None:
        self.years = years

    def handle(self, query: ListAcademicYears) -> Page[AcademicYear]:
        filter_status = query.status.value if query.status is not None else None
        search = (query.search or "").strip()
        search_filter = {"search": search} if search else {}
        return Page(
            items=self.years.list_page(
                query.page, query.limit, filter_status, **search_filter
            ),
            total=self.years.count(filter_status, **search_filter),
        )
