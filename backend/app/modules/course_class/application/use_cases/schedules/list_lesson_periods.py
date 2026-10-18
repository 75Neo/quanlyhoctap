"""Simple operations for lesson period."""

from app.modules.course_class.domain.entities.lesson_period import LessonPeriod
from app.modules.course_class.domain.repositories.lesson_period_repository import (
    LessonPeriodRepository,
)


class ListLessonPeriodsUseCase:
    def __init__(self, repository: LessonPeriodRepository) -> None:
        self.repository = repository

    def execute(self, page: int, limit: int) -> tuple[list[LessonPeriod], int]:
        return self.repository.list_page(page, limit), self.repository.count()
