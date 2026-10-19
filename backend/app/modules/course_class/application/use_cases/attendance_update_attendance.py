"""Simple operations for attendance."""

from collections.abc import Callable, Mapping
from dataclasses import replace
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


class UpdateAttendanceUseCase:
    def __init__(
        self,
        repository: AttendanceRepository,
        lecturer_teaches_session: Callable[[str, str], bool],
        validate_references: Callable[[Mapping[str, Any]], str | None],
    ) -> None:
        self.repository = repository
        self.lecturer_teaches_session = lecturer_teaches_session
        self.validate_references = validate_references

    def execute(
        self, key: tuple[str, ...], data: Mapping[str, Any], lecturer_id: str
    ) -> Result[Attendance, ResourceError]:
        if not self.lecturer_teaches_session(key[0], lecturer_id):
            return Err(ResourceNotFound("Attendance"))
        entity = self.repository.get_by_class_session_id_and_enrollment_id(
            key[0], key[1]
        )
        if entity is None:
            return Err(ResourceNotFound("Attendance"))
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in data.items()
        }
        values["marked_by"] = lecturer_id
        values["updated_at"] = datetime.now(UTC)
        updated = replace(entity, **values)
        error = self.validate_references(vars(updated))
        if error:
            return Err(ResourceConflict(error))
        return self._write(lambda: self.repository.update(updated))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Ok(callback())
        except StorageConflict:
            return Err(ResourceConflict("Attendance conflicts with existing data"))
