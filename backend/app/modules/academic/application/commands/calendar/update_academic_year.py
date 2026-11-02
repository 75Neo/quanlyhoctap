from dataclasses import dataclass
from datetime import date

from returns.pipeline import is_successful
from returns.result import Failure, Result, Success

from app.modules.academic.application.errors import (
    CalendarConflict,
    CalendarError,
    CalendarNotFound,
)
from app.modules.academic.domain.entities import AcademicYear
from app.modules.academic.domain.repositories import (
    AcademicYearRepository,
    CalendarStorageConflict,
    SemesterRepository,
)
from app.modules.academic.domain.types import AcademicYearStatus


@dataclass(frozen=True, slots=True)
class UpdateAcademicYear:
    id: str
    code: str | None = None
    start_year: int | None = None
    end_year: int | None = None
    start_date: date | None = None
    end_date: date | None = None
    status: AcademicYearStatus | None = None


class UpdateAcademicYearHandler:
    def __init__(
        self, years: AcademicYearRepository, semesters: SemesterRepository
    ) -> None:
        self.years = years
        self.semesters = semesters

    def handle(
        self, command: UpdateAcademicYear
    ) -> Result[AcademicYear, CalendarError]:
        existing = self.years.get_by_id(command.id)
        if existing is None:
            return Failure(CalendarNotFound("Academic year"))
        revised = existing.revise(
            semesters=self.semesters.list_by_academic_year(existing.id),
            code=command.code,
            start_year=command.start_year,
            end_year=command.end_year,
            start_date=command.start_date,
            end_date=command.end_date,
            status=command.status,
        )
        if not is_successful(revised):
            return Failure(CalendarConflict(str(revised.failure())))
        return self._save(revised.unwrap(), existing)

    def _save(
        self, year: AcademicYear, existing: AcademicYear
    ) -> Result[AcademicYear, CalendarError]:
        if year.code != existing.code and self.years.get_by_code(year.code):
            return Failure(CalendarConflict("Academic year code already exists"))
        try:
            return Success(self.years.update(year))
        except CalendarStorageConflict:
            return Failure(
                CalendarConflict("Academic year conflicts with existing data")
            )
