"""Simple operations for attendance."""

from app.modules.course_class.domain.entities.attendance import Attendance
from app.modules.course_class.domain.repositories.attendance_repository import (
    AttendanceRepository,
)


class ListAttendanceRecordsUseCase:
    def __init__(self, repository: AttendanceRepository) -> None:
        self.repository = repository

    def execute(
        self, page: int, limit: int, lecturer_id: str
    ) -> tuple[list[Attendance], int]:
        return (
            self.repository.list_page(page, limit, lecturer_id),
            self.repository.count(lecturer_id),
        )
