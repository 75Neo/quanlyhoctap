from dataclasses import dataclass
from datetime import date
from uuid import uuid4

from returns.pipeline import is_successful
from returns.result import Failure, Result, Success

from app.modules.academic.application.errors import CalendarConflict, CalendarError
from app.modules.academic.domain.entities import AcademicYear
from app.modules.academic.domain.repositories import (
    AcademicYearRepository,
    CalendarStorageConflict,
)
from app.modules.academic.domain.types import AcademicYearStatus


@dataclass(frozen=True, slots=True)
class CreateAcademicYear:
    code: str
    start_year: int
    end_year: int
    start_date: date
    end_date: date


class CreateAcademicYearHandler:
    def __init__(self, years: AcademicYearRepository) -> None:
        self.years = years

    def handle(
        self, command: CreateAcademicYear
    ) -> Result[AcademicYear, CalendarError]:
        checked = AcademicYear(
            id=str(uuid4()),
            code=command.code,
            start_year=command.start_year,
            end_year=command.end_year,
            start_date=command.start_date,
            end_date=command.end_date,
            status=AcademicYearStatus.PLANNED,
        ).validate()
        if not is_successful(checked):
            return Failure(CalendarConflict(str(checked.failure())))
        return self._save(checked.unwrap())

    def _save(self, year: AcademicYear) -> Result[AcademicYear, CalendarError]:
        if self.years.get_by_code(year.code) is not None:
            return Failure(CalendarConflict("Academic year code already exists"))
        try:
            return Success(self.years.add(year))
        except CalendarStorageConflict:
            return Failure(
                CalendarConflict("Academic year conflicts with existing data")
            )
