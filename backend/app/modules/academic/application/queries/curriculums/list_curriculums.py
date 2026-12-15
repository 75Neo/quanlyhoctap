from dataclasses import dataclass

from app.modules.academic.domain.entities import Curriculum
from app.modules.academic.domain.repositories import (
    CurriculumRepository,
)
from app.modules.academic.domain.types import CurriculumStatus
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListCurriculums:
    page: int
    limit: int
    status: CurriculumStatus | None = None
    search: str | None = None


class ListCurriculumsHandler:
    def __init__(self, curriculums: CurriculumRepository) -> None:
        self.curriculums = curriculums

    def handle(self, query: ListCurriculums) -> Page[Curriculum]:
        filter_status = query.status.value if query.status is not None else None
        search = (query.search or "").strip()
        search_filter = {"search": search} if search else {}
        return Page(
            items=self.curriculums.list_page(
                query.page, query.limit, filter_status, **search_filter
            ),
            total=self.curriculums.count(filter_status, **search_filter),
        )
