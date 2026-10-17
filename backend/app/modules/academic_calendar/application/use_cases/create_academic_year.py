from uuid import uuid4

from app.modules.academic_calendar.application.dto import CreateAcademicYearRequest
from app.modules.academic_calendar.application.errors import (
    CalendarConflict,
    CalendarError,
)
from app.modules.academic_calendar.domain.entities import AcademicYear
from app.modules.academic_calendar.domain.enums import AcademicYearStatus
from app.modules.academic_calendar.domain.errors import CalendarRuleViolation
from app.modules.academic_calendar.domain.repositories import (
    AcademicYearRepository,
    CalendarStorageConflict,
)
from app.shared.result import Err, Ok, Result


class CreateAcademicYearUseCase:
    def __init__(self, years: AcademicYearRepository) -> None:
        self.years = years

    def execute(
        self, request: CreateAcademicYearRequest
    ) -> Result[AcademicYear, CalendarError]:
        try:
            year = AcademicYear(
                id=str(uuid4()),
                code=request.code,
                start_year=request.start_year,
                end_year=request.end_year,
                start_date=request.start_date,
                end_date=request.end_date,
                status=AcademicYearStatus.PLANNED,
            )
        except CalendarRuleViolation as error:
            return Err(CalendarConflict(str(error)))
        if self.years.get_by_code(year.code) is not None:
            return Err(CalendarConflict("Academic year code already exists"))
        try:
            return Ok(self.years.add(year))
        except CalendarStorageConflict:
            return Err(CalendarConflict("Academic year conflicts with existing data"))
