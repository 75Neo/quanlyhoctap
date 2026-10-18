"""Simple operations for exam schedule."""

from collections.abc import Callable, Mapping
from dataclasses import replace
from typing import Any
from uuid import UUID

from app.modules.course_class.domain.entities.exam_schedule import ExamSchedule
from app.modules.course_class.domain.repositories.exam_schedule_repository import (
    ExamScheduleRepository,
)
from app.shared.resource_errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)
from app.shared.result import Err, Ok, Result


class UpdateExamScheduleUseCase:
    def __init__(
        self,
        repository: ExamScheduleRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None] | None = None,
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def execute(
        self, key: tuple[str, ...], data: Mapping[str, Any]
    ) -> Result[ExamSchedule, ResourceError]:
        entity = self.repository.get_by_id(key[0])
        if entity is None:
            return Err(ResourceNotFound("Exam Schedule"))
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
            return Err(ResourceConflict("Exam Schedule conflicts with existing data"))
