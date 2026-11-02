"""Simple operations for class schedule."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any
from uuid import UUID, uuid4

from returns.result import Failure, Result, Success

from app.modules.course_class.domain.entities.class_schedule import ClassSchedule
from app.modules.course_class.domain.repositories.class_schedule_repository import (
    ClassScheduleRepository,
)
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class CreateClassSchedule:
    data: Mapping[str, Any]


class CreateClassScheduleHandler:
    def __init__(
        self,
        repository: ClassScheduleRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None] | None = None,
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def handle(
        self, command: CreateClassSchedule
    ) -> Result[ClassSchedule, ResourceError]:
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in command.data.items()
        }
        values["id"] = str(uuid4())
        error = self.validate_references(values) if self.validate_references else None
        if error:
            return Failure(ResourceConflict(error))
        return self._write(lambda: self.repository.add(ClassSchedule(**values)))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(
                ResourceConflict("Class Schedule conflicts with existing data")
            )
