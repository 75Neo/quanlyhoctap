from app.modules.academic_calendar.application.errors import CalendarNotFound
from app.modules.academic_calendar.domain.entities import AcademicYear
from app.modules.academic_calendar.domain.repositories import AcademicYearRepository
from app.shared.result import Err, Ok, Result


class GetAcademicYearUseCase:
    def __init__(self, years: AcademicYearRepository) -> None:
        self.years = years

    def execute(self, id: str) -> Result[AcademicYear, CalendarNotFound]:
        year = self.years.get_by_id(id)
        return Ok(year) if year is not None else Err(CalendarNotFound("Academic year"))
