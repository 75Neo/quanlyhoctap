"""Simple operations for lesson period."""

from collections.abc import Callable, Mapping
from dataclasses import replace
from typing import Any
from uuid import UUID

from app.modules.course_class.domain.entities.lesson_period import LessonPeriod
from app.modules.course_class.domain.repositories.lesson_period_repository import (
    LessonPeriodRepository,
)
from app.shared.resource_errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)
from app.shared.result import Err, Ok, Result


class UpdateLessonPeriodUseCase:
    def __init__(
        self,
        repository: LessonPeriodRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None] | None = None,
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def execute(
        self, key: tuple[str, ...], data: Mapping[str, Any]
    ) -> Result[LessonPeriod, ResourceError]:
        entity = self.repository.get_by_period_no(key[0])
        if entity is None:
            return Err(ResourceNotFound("Lesson Period"))
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in data.items()
        }
        error = (
            self.validate_references({**vars(entity), **values})
            if self.validate_references
            else None
        )
        if error:
            return Err(ResourceConflict(error))
        updated = replace(entity, **values)
        return self._write(lambda: self.repository.update(updated))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Ok(callback())
        except StorageConflict:
            return Err(ResourceConflict("Lesson Period conflicts with existing data"))
