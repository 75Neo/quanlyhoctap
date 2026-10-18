"""Simple operations for grade."""

from collections.abc import Callable, Mapping
from dataclasses import replace
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from app.modules.grading.domain.entities.grade import Grade
from app.modules.grading.domain.repositories.grade_repository import GradeRepository
from app.shared.resource_errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)
from app.shared.result import Err, Ok, Result


class UpdateGradeUseCase:
    def __init__(
        self,
        repository: GradeRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None] | None = None,
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def execute(
        self, key: tuple[str, ...], data: Mapping[str, Any], actor_id: str
    ) -> Result[Grade, ResourceError]:
        entity = self.repository.get_by_enrollment_id_and_grade_component_id(
            key[0], key[1]
        )
        if entity is None:
            return Err(ResourceNotFound("Grade"))
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in data.items()
        }
        values["enrollment_id"] = entity.enrollment_id
        values["grade_component_id"] = entity.grade_component_id
        values["updated_by"] = actor_id
        values.setdefault("score", entity.score)
        error = self.validate_references(values) if self.validate_references else None
        if error:
            return Err(ResourceConflict(error))
        values["updated_at"] = datetime.now(UTC)
        updated = replace(entity, **values)
        return self._write(lambda: self.repository.update(updated))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Ok(callback())
        except StorageConflict:
            return Err(ResourceConflict("Grade conflicts with existing data"))
