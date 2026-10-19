"""Simple operations for class schedule."""

from collections.abc import Callable, Mapping
from typing import Any
from uuid import UUID, uuid4

from app.modules.course_class.domain.entities.class_schedule import ClassSchedule
from app.modules.course_class.domain.repositories.class_schedule_repository import (
    ClassScheduleRepository,
)
from app.shared.resource_errors import (
    ResourceConflict,
    ResourceError,
    StorageConflict,
)
from app.shared.result import Err, Ok, Result


class CreateClassScheduleUseCase:
    def __init__(
        self,
        repository: ClassScheduleRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None] | None = None,
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def execute(self, data: Mapping[str, Any]) -> Result[ClassSchedule, ResourceError]:
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in data.items()
        }
        values["id"] = str(uuid4())
        error = self.validate_references(values) if self.validate_references else None
        if error:
            return Err(ResourceConflict(error))
        return self._write(lambda: self.repository.add(ClassSchedule(**values)))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Ok(callback())
        except StorageConflict:
            return Err(ResourceConflict("Class Schedule conflicts with existing data"))
