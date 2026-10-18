"""Simple operations for class session."""

from collections.abc import Callable, Mapping
from typing import Any
from uuid import UUID, uuid4

from app.modules.course_class.domain.entities.class_session import ClassSession
from app.modules.course_class.domain.repositories.class_session_repository import (
    ClassSessionRepository,
)
from app.shared.resource_errors import (
    ResourceConflict,
    ResourceError,
    StorageConflict,
)
from app.shared.result import Err, Ok, Result


class CreateClassSessionUseCase:
    def __init__(
        self,
        repository: ClassSessionRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None] | None = None,
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def execute(self, data: Mapping[str, Any]) -> Result[ClassSession, ResourceError]:
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in data.items()
        }
        values["id"] = str(uuid4())
        error = self.validate_references(values) if self.validate_references else None
        if error:
            return Err(ResourceConflict(error))
        return self._write(lambda: self.repository.add(ClassSession(**values)))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Ok(callback())
        except StorageConflict:
            return Err(ResourceConflict("Class Session conflicts with existing data"))
