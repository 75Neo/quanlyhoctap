"""Simple operations for course class."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from returns.result import Failure, Result, Success

from app.modules.course_class.domain.entities.course_class import CourseClass
from app.modules.course_class.domain.repositories.course_class_repository import (
    CourseClassRepository,
)
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class UpdateCourseClass:
    key: tuple[str, ...]
    data: Mapping[str, Any]


class UpdateCourseClassHandler:
    def __init__(
        self,
        repository: CourseClassRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None] | None = None,
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def handle(self, command: UpdateCourseClass) -> Result[CourseClass, ResourceError]:
        entity = self.repository.get_by_id(command.key[0])
        if entity is None:
            return Failure(ResourceNotFound("Course Class"))
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in command.data.items()
        }
        if set(values) - {
            "course_id",
            "semester_id",
            "class_code",
            "capacity",
            "status",
        }:
            return Failure(
                ResourceConflict("Grade finalization requires the dedicated workflow")
            )
        if entity.finalized_at is not None:
            return Failure(
                ResourceConflict("Finalized course classes cannot be modified")
            )
        error = (
            self.validate_references({**vars(entity), **values})
            if self.validate_references
            else None
        )
        if error:
            return Failure(ResourceConflict(error))
        values["updated_at"] = datetime.now(UTC)
        updated = replace(entity, **values)
        return self._write(lambda: self.repository.update(updated))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(
                ResourceConflict("Course Class conflicts with existing data")
            )
