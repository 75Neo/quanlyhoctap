"""Simple operations for class schedule."""

from collections.abc import Callable
from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.course_class.domain.repositories.class_schedule_repository import (
    ClassScheduleRepository,
)
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class DeleteClassSchedule:
    key: tuple[str, ...]


class DeleteClassScheduleHandler:
    def __init__(
        self, repository: ClassScheduleRepository, is_referenced: Callable[[str], bool]
    ) -> None:
        self.repository = repository
        self.is_referenced = is_referenced

    def handle(self, command: DeleteClassSchedule) -> Result[None, ResourceError]:
        entity = self.repository.get_by_id(command.key[0])
        if entity is None:
            return Failure(ResourceNotFound("Class Schedule"))
        if self.is_referenced(entity.id):
            return Failure(ResourceConflict("Class schedule has generated sessions"))
        return self._write(lambda: self.repository.remove(entity))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(
                ResourceConflict("Class Schedule conflicts with existing data")
            )
