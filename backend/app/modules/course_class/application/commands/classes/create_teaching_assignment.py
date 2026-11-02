"""Simple operations for teaching assignment."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from returns.result import Failure, Result, Success

from app.modules.course_class.domain.entities.teaching_assignment import (
    TeachingAssignment,
)
from app.modules.course_class.domain.repositories.teaching_assignment_repository import (
    TeachingAssignmentRepository,
)
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class CreateTeachingAssignment:
    data: Mapping[str, Any]


class CreateTeachingAssignmentHandler:
    def __init__(
        self,
        repository: TeachingAssignmentRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None] | None = None,
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def handle(
        self, command: CreateTeachingAssignment
    ) -> Result[TeachingAssignment, ResourceError]:
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in command.data.items()
        }
        values["assigned_at"] = datetime.now(UTC)
        error = self.validate_references(values) if self.validate_references else None
        if error:
            return Failure(ResourceConflict(error))
        return self._write(lambda: self.repository.add(TeachingAssignment(**values)))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(
                ResourceConflict("Teaching Assignment conflicts with existing data")
            )
