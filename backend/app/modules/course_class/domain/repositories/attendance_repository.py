from typing import Protocol

from app.modules.course_class.domain.entities.attendance import Attendance


class AttendanceRepository(Protocol):
    def get_by_class_session_id_and_enrollment_id(
        self, class_session_id: str, enrollment_id: str
    ) -> Attendance | None: ...
    def list_page(
        self,
        page: int,
        limit: int,
        lecturer_id: str,
        class_session_id: str | None = None,
    ) -> list[Attendance]: ...
    def count(self, lecturer_id: str, class_session_id: str | None = None) -> int: ...
    def add(self, entity: Attendance) -> Attendance: ...
    def update(self, entity: Attendance) -> Attendance: ...
