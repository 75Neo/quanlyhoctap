from collections.abc import Callable

from app.modules.academic_calendar.application.errors import (
    CalendarConflict,
    CalendarError,
    CalendarNotFound,
)
from app.modules.academic_calendar.domain.repositories import (
    CalendarStorageConflict,
    SemesterRepository,
)
from app.shared.result import Err, Ok, Result


class DeleteSemesterUseCase:
    def __init__(
        self, semesters: SemesterRepository, is_referenced: Callable[[str], bool]
    ) -> None:
        self.semesters = semesters
        self.is_referenced = is_referenced

    def execute(self, id: str) -> Result[None, CalendarError]:
        semester = self.semesters.get_by_id(id)
        if semester is None:
            return Err(CalendarNotFound("Semester"))
        if self.is_referenced(id):
            return Err(
                CalendarConflict("Semester has course classes or registration periods")
            )
        try:
            self.semesters.remove(semester)
            return Ok(None)
        except CalendarStorageConflict:
            return Err(CalendarConflict("Semester is referenced by other records"))
