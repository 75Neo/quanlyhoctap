from dataclasses import dataclass

from returns.pipeline import is_successful
from returns.result import Failure, Result, Success

from app.modules.academic.application.errors import (
    CalendarConflict,
    CalendarError,
    CalendarNotFound,
)
from app.modules.academic.domain.repositories import (
    AcademicYearRepository,
    CalendarStorageConflict,
    SemesterRepository,
)


@dataclass(frozen=True, slots=True)
class DeleteAcademicYear:
    id: str


class DeleteAcademicYearHandler:
    def __init__(
        self, years: AcademicYearRepository, semesters: SemesterRepository
    ) -> None:
        self.years = years
        self.semesters = semesters

    def handle(self, command: DeleteAcademicYear) -> Result[None, CalendarError]:
        year = self.years.get_by_id(command.id)
        if year is None:
            return Failure(CalendarNotFound("Academic year"))
        allowed = year.ensure_can_delete(
            self.semesters.list_by_academic_year(command.id)
        )
        if not is_successful(allowed):
            return allowed.alt(lambda error: CalendarConflict(str(error)))
        try:
            self.years.remove(year)
            return Success(None)
        except CalendarStorageConflict:
            return Failure(
                CalendarConflict("Academic year is referenced by other records")
            )
