from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.academic.application.errors import CalendarNotFound
from app.modules.academic.domain.entities import AcademicYear
from app.modules.academic.domain.repositories import AcademicYearRepository


@dataclass(frozen=True, slots=True)
class GetAcademicYear:
    id: str


class GetAcademicYearHandler:
    def __init__(self, years: AcademicYearRepository) -> None:
        self.years = years

    def handle(self, query: GetAcademicYear) -> Result[AcademicYear, CalendarNotFound]:
        year = self.years.get_by_id(query.id)
        return (
            Success(year)
            if year is not None
            else Failure(CalendarNotFound("Academic year"))
        )
