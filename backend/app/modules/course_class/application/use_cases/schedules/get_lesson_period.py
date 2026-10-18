"""Simple operations for lesson period."""

from app.modules.course_class.domain.entities.lesson_period import LessonPeriod
from app.modules.course_class.domain.repositories.lesson_period_repository import (
    LessonPeriodRepository,
)
from app.shared.resource_errors import (
    ResourceError,
    ResourceNotFound,
)
from app.shared.result import Err, Ok, Result


class GetLessonPeriodUseCase:
    def __init__(self, repository: LessonPeriodRepository) -> None:
        self.repository = repository

    def execute(self, key: tuple[str, ...]) -> Result[LessonPeriod, ResourceError]:
        entity = self.repository.get_by_period_no(key[0])
        return (
            Ok(entity) if entity is not None else Err(ResourceNotFound("Lesson Period"))
        )
