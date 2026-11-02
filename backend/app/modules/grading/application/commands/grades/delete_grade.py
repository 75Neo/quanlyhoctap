"""Simple operations for grade."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

from returns.result import Failure, Result, Success

from app.modules.grading.domain.repositories.grade_repository import GradeRepository
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class DeleteGrade:
    key: tuple[str, ...]
    actor_id: str


class DeleteGradeHandler:
    def __init__(
        self,
        repository: GradeRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None],
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def handle(self, command: DeleteGrade) -> Result[None, ResourceError]:
        entity = self.repository.get_by_enrollment_id_and_grade_component_id(
            command.key[0], command.key[1]
        )
        if entity is None:
            return Failure(ResourceNotFound("Grade"))
        error = self.validate_references(
            {
                "enrollment_id": entity.enrollment_id,
                "grade_component_id": entity.grade_component_id,
                "score": entity.score,
                "updated_by": command.actor_id,
            }
        )
        if error:
            return Failure(ResourceConflict(error))
        return self._write(lambda: self.repository.remove(entity))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(ResourceConflict("Grade conflicts with existing data"))
