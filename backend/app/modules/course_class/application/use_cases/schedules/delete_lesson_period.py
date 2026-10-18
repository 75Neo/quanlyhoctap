"""Simple operations for lesson period."""

from collections.abc import Callable

from app.modules.course_class.domain.repositories.lesson_period_repository import (
    LessonPeriodRepository,
)
from app.shared.resource_errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)
from app.shared.result import Err, Ok, Result


class DeleteLessonPeriodUseCase:
    def __init__(self, repository: LessonPeriodRepository) -> None:
        self.repository = repository

    def execute(self, key: tuple[str, ...]) -> Result[None, ResourceError]:
        entity = self.repository.get_by_period_no(key[0])
        if entity is None:
            return Err(ResourceNotFound("Lesson Period"))
        return self._write(lambda: self.repository.remove(entity))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Ok(callback())
        except StorageConflict:
            return Err(ResourceConflict("Lesson Period conflicts with existing data"))
