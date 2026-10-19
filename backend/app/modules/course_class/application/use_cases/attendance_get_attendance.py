"""Simple operations for attendance."""

from collections.abc import Callable

from app.modules.course_class.domain.entities.attendance import Attendance
from app.modules.course_class.domain.repositories.attendance_repository import (
    AttendanceRepository,
)
from app.shared.resource_errors import (
    ResourceError,
    ResourceNotFound,
)
from app.shared.result import Err, Ok, Result


class GetAttendanceUseCase:
    def __init__(
        self,
        repository: AttendanceRepository,
        lecturer_teaches_session: Callable[[str, str], bool],
    ) -> None:
        self.repository = repository
        self.lecturer_teaches_session = lecturer_teaches_session

    def execute(
        self, key: tuple[str, ...], lecturer_id: str
    ) -> Result[Attendance, ResourceError]:
        if not self.lecturer_teaches_session(key[0], lecturer_id):
            return Err(ResourceNotFound("Attendance"))
        entity = self.repository.get_by_class_session_id_and_enrollment_id(
            key[0], key[1]
        )
        return Ok(entity) if entity is not None else Err(ResourceNotFound("Attendance"))
