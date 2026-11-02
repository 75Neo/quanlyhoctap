from collections.abc import Callable
from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.academic.application.errors import (
    CalendarConflict,
    CalendarError,
    CalendarNotFound,
)
from app.modules.academic.domain.repositories import (
    CalendarStorageConflict,
    SemesterRepository,
)


@dataclass(frozen=True, slots=True)
class DeleteSemester:
    id: str


class DeleteSemesterHandler:
    def __init__(
        self, semesters: SemesterRepository, is_referenced: Callable[[str], bool]
    ) -> None:
        self.semesters = semesters
        self.is_referenced = is_referenced

    def handle(self, command: DeleteSemester) -> Result[None, CalendarError]:
        semester = self.semesters.get_by_id(command.id)
        if semester is None:
            return Failure(CalendarNotFound("Semester"))
        if self.is_referenced(command.id):
            return Failure(
                CalendarConflict("Semester has course classes or registration periods")
            )
        try:
            self.semesters.remove(semester)
            return Success(None)
        except CalendarStorageConflict:
            return Failure(CalendarConflict("Semester is referenced by other records"))
