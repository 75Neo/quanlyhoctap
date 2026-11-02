"""Simple operations for grade component."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any
from uuid import UUID, uuid4

from returns.result import Failure, Result, Success

from app.modules.grading.domain.entities.grade_component import GradeComponent
from app.modules.grading.domain.repositories.grade_component_repository import (
    GradeComponentRepository,
)
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class CreateGradeComponent:
    data: Mapping[str, Any]


class CreateGradeComponentHandler:
    def __init__(
        self,
        repository: GradeComponentRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None] | None = None,
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def handle(
        self, command: CreateGradeComponent
    ) -> Result[GradeComponent, ResourceError]:
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in command.data.items()
        }
        values["id"] = str(uuid4())
        error = self.validate_references(values) if self.validate_references else None
        if error:
            return Failure(ResourceConflict(error))
        return self._write(lambda: self.repository.add(GradeComponent(**values)))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(
                ResourceConflict("Grade Component conflicts with existing data")
            )
