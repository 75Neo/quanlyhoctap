"""Simple operations for lesson period."""

from dataclasses import dataclass

from app.modules.course_class.domain.entities.lesson_period import LessonPeriod
from app.modules.course_class.domain.repositories.lesson_period_repository import (
    LessonPeriodRepository,
)
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListLessonPeriods:
    page: int
    limit: int
    search: str | None = None


class ListLessonPeriodsHandler:
    def __init__(self, repository: LessonPeriodRepository) -> None:
        self.repository = repository

    def handle(self, query: ListLessonPeriods) -> Page[LessonPeriod]:
        return Page(
            items=self.repository.list_page(
                query.page, query.limit, search=query.search
            ),
            total=self.repository.count(search=query.search),
        )
