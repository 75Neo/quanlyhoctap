"""Simple operations for attendance."""

from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from app.modules.course_class.domain.entities.attendance import Attendance
from app.modules.course_class.domain.repositories.attendance_repository import (
    AttendanceRepository,
)
from app.shared.resource_errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)
from app.shared.result import Err, Ok, Result


class CreateAttendanceUseCase:
    def __init__(
        self,
        repository: AttendanceRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None],
        lecturer_teaches_session: Callable[[str, str], bool],
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references
        self.lecturer_teaches_session = lecturer_teaches_session

    def execute(
        self, data: Mapping[str, Any], lecturer_id: str
    ) -> Result[Attendance, ResourceError]:
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in data.items()
        }
        if not self.lecturer_teaches_session(values["class_session_id"], lecturer_id):
            return Err(ResourceNotFound("Attendance"))
        values["marked_by"] = lecturer_id
        values["marked_at"] = datetime.now(UTC)
        values["updated_at"] = datetime.now(UTC)
        error = self.validate_references(values)
        if error:
            return Err(ResourceConflict(error))
        return self._write(lambda: self.repository.add(Attendance(**values)))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Ok(callback())
        except StorageConflict:
            return Err(ResourceConflict("Attendance conflicts with existing data"))
