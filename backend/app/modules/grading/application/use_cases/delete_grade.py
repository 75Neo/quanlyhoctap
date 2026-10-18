"""Simple operations for grade."""

from collections.abc import Callable, Mapping
from typing import Any

from app.modules.grading.domain.repositories.grade_repository import GradeRepository
from app.shared.resource_errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)
from app.shared.result import Err, Ok, Result


class DeleteGradeUseCase:
    def __init__(
        self,
        repository: GradeRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None],
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def execute(
        self, key: tuple[str, ...], actor_id: str
    ) -> Result[None, ResourceError]:
        entity = self.repository.get_by_enrollment_id_and_grade_component_id(
            key[0], key[1]
        )
        if entity is None:
            return Err(ResourceNotFound("Grade"))
        error = self.validate_references(
            {
                "enrollment_id": entity.enrollment_id,
                "grade_component_id": entity.grade_component_id,
                "score": entity.score,
                "updated_by": actor_id,
            }
        )
        if error:
            return Err(ResourceConflict(error))
        return self._write(lambda: self.repository.remove(entity))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Ok(callback())
        except StorageConflict:
            return Err(ResourceConflict("Grade conflicts with existing data"))
