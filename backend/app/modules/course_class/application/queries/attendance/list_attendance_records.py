"""Simple operations for attendance."""

from dataclasses import dataclass

from app.modules.course_class.domain.entities.attendance import Attendance
from app.modules.course_class.domain.repositories.attendance_repository import (
    AttendanceRepository,
)
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListAttendanceRecords:
    page: int
    limit: int
    lecturer_id: str
    class_session_id: str | None = None


class ListAttendanceRecordsHandler:
    def __init__(self, repository: AttendanceRepository) -> None:
        self.repository = repository

    def handle(self, query: ListAttendanceRecords) -> Page[Attendance]:
        return Page(
            items=self.repository.list_page(
                query.page, query.limit, query.lecturer_id, query.class_session_id
            ),
            total=self.repository.count(query.lecturer_id, query.class_session_id),
        )
