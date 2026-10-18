"""Simple operations for teaching assignment."""

from collections.abc import Callable, Mapping
from dataclasses import replace
from typing import Any
from uuid import UUID

from app.modules.course_class.domain.entities.teaching_assignment import (
    TeachingAssignment,
)
from app.modules.course_class.domain.repositories.teaching_assignment_repository import (
    TeachingAssignmentRepository,
)
from app.shared.resource_errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)
from app.shared.result import Err, Ok, Result


class UpdateTeachingAssignmentUseCase:
    def __init__(
        self,
        repository: TeachingAssignmentRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None] | None = None,
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def execute(
        self, key: tuple[str, ...], data: Mapping[str, Any]
    ) -> Result[TeachingAssignment, ResourceError]:
        entity = self.repository.get_by_course_class_id_and_lecturer_id(key[0], key[1])
        if entity is None:
            return Err(ResourceNotFound("Teaching Assignment"))
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in data.items()
        }
        error = self.validate_references(values) if self.validate_references else None
        if error:
            return Err(ResourceConflict(error))
        updated = replace(entity, **values)
        return self._write(lambda: self.repository.update(updated))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Ok(callback())
        except StorageConflict:
            return Err(
                ResourceConflict("Teaching Assignment conflicts with existing data")
            )
