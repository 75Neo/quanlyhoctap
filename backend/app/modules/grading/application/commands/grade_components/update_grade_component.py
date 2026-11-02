"""Simple operations for grade component."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from typing import Any
from uuid import UUID

from returns.result import Failure, Result, Success

from app.modules.grading.domain.entities.grade_component import GradeComponent
from app.modules.grading.domain.repositories.grade_component_repository import (
    GradeComponentRepository,
)
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class UpdateGradeComponent:
    key: tuple[str, ...]
    data: Mapping[str, Any]


class UpdateGradeComponentHandler:
    def __init__(
        self,
        repository: GradeComponentRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None] | None = None,
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def handle(
        self, command: UpdateGradeComponent
    ) -> Result[GradeComponent, ResourceError]:
        entity = self.repository.get_by_id(command.key[0])
        if entity is None:
            return Failure(ResourceNotFound("Grade Component"))
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in command.data.items()
        }
        error = (
            self.validate_references({**vars(entity), **values})
            if self.validate_references
            else None
        )
        if error:
            return Failure(ResourceConflict(error))
        updated = replace(entity, **values)
        return self._write(lambda: self.repository.update(updated))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(
                ResourceConflict("Grade Component conflicts with existing data")
            )
