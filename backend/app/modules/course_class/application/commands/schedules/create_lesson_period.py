"""Simple operations for lesson period."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any
from uuid import UUID

from returns.result import Failure, Result, Success

from app.modules.course_class.domain.entities.lesson_period import LessonPeriod
from app.modules.course_class.domain.repositories.lesson_period_repository import (
    LessonPeriodRepository,
)
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class CreateLessonPeriod:
    data: Mapping[str, Any]


class CreateLessonPeriodHandler:
    def __init__(
        self,
        repository: LessonPeriodRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None] | None = None,
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def handle(
        self, command: CreateLessonPeriod
    ) -> Result[LessonPeriod, ResourceError]:
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in command.data.items()
        }
        error = self.validate_references(values) if self.validate_references else None
        if error:
            return Failure(ResourceConflict(error))
        return self._write(lambda: self.repository.add(LessonPeriod(**values)))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(
                ResourceConflict("Lesson Period conflicts with existing data")
            )
