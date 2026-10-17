from app.modules.academic_calendar.application.dto import UpdateAcademicYearRequest
from app.modules.academic_calendar.application.errors import (
    CalendarConflict,
    CalendarError,
    CalendarNotFound,
)
from app.modules.academic_calendar.domain.entities import AcademicYear
from app.modules.academic_calendar.domain.errors import CalendarRuleViolation
from app.modules.academic_calendar.domain.repositories import (
    AcademicYearRepository,
    CalendarStorageConflict,
    SemesterRepository,
)
from app.shared.result import Err, Ok, Result


class UpdateAcademicYearUseCase:
    def __init__(
        self, years: AcademicYearRepository, semesters: SemesterRepository
    ) -> None:
        self.years = years
        self.semesters = semesters

    def execute(
        self, request: UpdateAcademicYearRequest
    ) -> Result[AcademicYear, CalendarError]:
        existing = self.years.get_by_id(request.id)
        if existing is None:
            return Err(CalendarNotFound("Academic year"))
        try:
            year = existing.revise(
                semesters=self.semesters.list_by_academic_year(existing.id),
                code=request.code,
                start_year=request.start_year,
                end_year=request.end_year,
                start_date=request.start_date,
                end_date=request.end_date,
                status=request.status,
            )
        except CalendarRuleViolation as error:
            return Err(CalendarConflict(str(error)))
        if year.code != existing.code and self.years.get_by_code(year.code):
            return Err(CalendarConflict("Academic year code already exists"))
        try:
            return Ok(self.years.update(year))
        except CalendarStorageConflict:
            return Err(CalendarConflict("Academic year conflicts with existing data"))
