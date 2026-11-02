"""Simple operations for lesson period."""

from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.course_class.domain.entities.lesson_period import LessonPeriod
from app.modules.course_class.domain.repositories.lesson_period_repository import (
    LessonPeriodRepository,
)
from app.shared.errors import (
    ResourceError,
    ResourceNotFound,
)


@dataclass(frozen=True, slots=True)
class GetLessonPeriod:
    key: tuple[str, ...]


class GetLessonPeriodHandler:
    def __init__(self, repository: LessonPeriodRepository) -> None:
        self.repository = repository

    def handle(self, query: GetLessonPeriod) -> Result[LessonPeriod, ResourceError]:
        entity = self.repository.get_by_period_no(query.key[0])
        return (
            Success(entity)
            if entity is not None
            else Failure(ResourceNotFound("Lesson Period"))
        )
