"""Simple operations for grade."""

from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from app.modules.grading.domain.entities.grade import Grade
from app.modules.grading.domain.repositories.grade_repository import GradeRepository
from app.shared.resource_errors import (
    ResourceConflict,
    ResourceError,
    StorageConflict,
)
from app.shared.result import Err, Ok, Result


class CreateGradeUseCase:
    def __init__(
        self,
        repository: GradeRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None] | None = None,
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def execute(
        self, data: Mapping[str, Any], actor_id: str
    ) -> Result[Grade, ResourceError]:
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in data.items()
        }
        values["updated_at"] = datetime.now(UTC)
        values["updated_by"] = actor_id
        error = self.validate_references(values) if self.validate_references else None
        if error:
            return Err(ResourceConflict(error))
        return self._write(lambda: self.repository.add(Grade(**values)))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Ok(callback())
        except StorageConflict:
            return Err(ResourceConflict("Grade conflicts with existing data"))
