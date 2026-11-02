"""Simple operations for attendance."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from returns.result import Failure, Result, Success

from app.modules.course_class.domain.entities.attendance import Attendance
from app.modules.course_class.domain.repositories.attendance_repository import (
    AttendanceRepository,
)
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class UpdateAttendance:
    key: tuple[str, ...]
    data: Mapping[str, Any]
    lecturer_id: str


class UpdateAttendanceHandler:
    def __init__(
        self,
        repository: AttendanceRepository,
        lecturer_teaches_session: Callable[[str, str], bool],
        validate_references: Callable[[Mapping[str, Any]], str | None],
    ) -> None:
        self.repository = repository
        self.lecturer_teaches_session = lecturer_teaches_session
        self.validate_references = validate_references

    def handle(self, command: UpdateAttendance) -> Result[Attendance, ResourceError]:
        if not self.lecturer_teaches_session(command.key[0], command.lecturer_id):
            return Failure(ResourceNotFound("Attendance"))
        entity = self.repository.get_by_class_session_id_and_enrollment_id(
            command.key[0], command.key[1]
        )
        if entity is None:
            return Failure(ResourceNotFound("Attendance"))
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in command.data.items()
        }
        values["marked_by"] = command.lecturer_id
        values["updated_at"] = datetime.now(UTC)
        updated = replace(entity, **values)
        error = self.validate_references(vars(updated))
        if error:
            return Failure(ResourceConflict(error))
        return self._write(lambda: self.repository.update(updated))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(ResourceConflict("Attendance conflicts with existing data"))
