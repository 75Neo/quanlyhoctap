"""Simple operations for lesson period."""

from collections.abc import Callable
from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.course_class.domain.repositories.lesson_period_repository import (
    LessonPeriodRepository,
)
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class DeleteLessonPeriod:
    key: tuple[str, ...]


class DeleteLessonPeriodHandler:
    def __init__(self, repository: LessonPeriodRepository) -> None:
        self.repository = repository

    def handle(self, command: DeleteLessonPeriod) -> Result[None, ResourceError]:
        entity = self.repository.get_by_period_no(command.key[0])
        if entity is None:
            return Failure(ResourceNotFound("Lesson Period"))
        return self._write(lambda: self.repository.remove(entity))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(
                ResourceConflict("Lesson Period conflicts with existing data")
            )
