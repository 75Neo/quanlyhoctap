from app.modules.academic_calendar.application.errors import (
    CalendarConflict,
    CalendarError,
    CalendarNotFound,
)
from app.modules.academic_calendar.domain.errors import CalendarRuleViolation
from app.modules.academic_calendar.domain.repositories import (
    AcademicYearRepository,
    CalendarStorageConflict,
    SemesterRepository,
)
from app.shared.result import Err, Ok, Result


class DeleteAcademicYearUseCase:
    def __init__(
        self, years: AcademicYearRepository, semesters: SemesterRepository
    ) -> None:
        self.years = years
        self.semesters = semesters

    def execute(self, id: str) -> Result[None, CalendarError]:
        year = self.years.get_by_id(id)
        if year is None:
            return Err(CalendarNotFound("Academic year"))
        try:
            year.ensure_can_delete(self.semesters.list_by_academic_year(id))
        except CalendarRuleViolation as error:
            return Err(CalendarConflict(str(error)))
        try:
            self.years.remove(year)
            return Ok(None)
        except CalendarStorageConflict:
            return Err(CalendarConflict("Academic year is referenced by other records"))
