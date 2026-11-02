"""Simple operations for attendance."""

from collections.abc import Callable
from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.course_class.domain.entities.attendance import Attendance
from app.modules.course_class.domain.repositories.attendance_repository import (
    AttendanceRepository,
)
from app.shared.errors import (
    ResourceError,
    ResourceNotFound,
)


@dataclass(frozen=True, slots=True)
class GetAttendance:
    key: tuple[str, ...]
    lecturer_id: str


class GetAttendanceHandler:
    def __init__(
        self,
        repository: AttendanceRepository,
        lecturer_teaches_session: Callable[[str, str], bool],
    ) -> None:
        self.repository = repository
        self.lecturer_teaches_session = lecturer_teaches_session

    def handle(self, query: GetAttendance) -> Result[Attendance, ResourceError]:
        if not self.lecturer_teaches_session(query.key[0], query.lecturer_id):
            return Failure(ResourceNotFound("Attendance"))
        entity = self.repository.get_by_class_session_id_and_enrollment_id(
            query.key[0], query.key[1]
        )
        return (
            Success(entity)
            if entity is not None
            else Failure(ResourceNotFound("Attendance"))
        )
