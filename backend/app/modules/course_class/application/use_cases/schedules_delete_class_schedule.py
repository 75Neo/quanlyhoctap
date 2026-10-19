"""Simple operations for class schedule."""

from collections.abc import Callable

from app.modules.course_class.domain.repositories.class_schedule_repository import (
    ClassScheduleRepository,
)
from app.shared.resource_errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)
from app.shared.result import Err, Ok, Result


class DeleteClassScheduleUseCase:
    def __init__(
        self, repository: ClassScheduleRepository, is_referenced: Callable[[str], bool]
    ) -> None:
        self.repository = repository
        self.is_referenced = is_referenced

    def execute(self, key: tuple[str, ...]) -> Result[None, ResourceError]:
        entity = self.repository.get_by_id(key[0])
        if entity is None:
            return Err(ResourceNotFound("Class Schedule"))
        if self.is_referenced(entity.id):
            return Err(ResourceConflict("Class schedule has generated sessions"))
        return self._write(lambda: self.repository.remove(entity))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Ok(callback())
        except StorageConflict:
            return Err(ResourceConflict("Class Schedule conflicts with existing data"))
