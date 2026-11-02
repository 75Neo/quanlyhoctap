"""Simple operations for teaching assignment."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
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
    ResourceNotFound,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class UpdateTeachingAssignment:
    key: tuple[str, ...]
    data: Mapping[str, Any]


class UpdateTeachingAssignmentHandler:
    def __init__(
        self,
        repository: TeachingAssignmentRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None] | None = None,
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def handle(
        self, command: UpdateTeachingAssignment
    ) -> Result[TeachingAssignment, ResourceError]:
        entity = self.repository.get_by_course_class_id_and_lecturer_id(
            command.key[0], command.key[1]
        )
        if entity is None:
            return Failure(ResourceNotFound("Teaching Assignment"))
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in command.data.items()
        }
        error = self.validate_references(values) if self.validate_references else None
        if error:
            return Failure(ResourceConflict(error))
        updated = replace(entity, **values)
        return self._write(lambda: self.repository.update(updated))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(
                ResourceConflict("Teaching Assignment conflicts with existing data")
            )
