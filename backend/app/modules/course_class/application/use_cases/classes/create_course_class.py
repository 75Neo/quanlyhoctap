"""Simple operations for course class."""

from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

from app.modules.course_class.domain.entities.course_class import CourseClass
from app.modules.course_class.domain.enums import GradingStatus
from app.modules.course_class.domain.repositories.course_class_repository import (
    CourseClassRepository,
)
from app.shared.resource_errors import (
    ResourceConflict,
    ResourceError,
    StorageConflict,
)
from app.shared.result import Err, Ok, Result


class CreateCourseClassUseCase:
    def __init__(
        self,
        repository: CourseClassRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None] | None = None,
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def execute(self, data: Mapping[str, Any]) -> Result[CourseClass, ResourceError]:
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in data.items()
        }
        values["id"] = str(uuid4())
        values.update(
            grading_status=GradingStatus.DRAFT, finalized_by=None, finalized_at=None
        )
        now = datetime.now(UTC)
        values.update(created_at=now, updated_at=now)
        error = self.validate_references(values) if self.validate_references else None
        if error:
            return Err(ResourceConflict(error))
        return self._write(lambda: self.repository.add(CourseClass(**values)))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Ok(callback())
        except StorageConflict:
            return Err(ResourceConflict("Course Class conflicts with existing data"))
