from dataclasses import dataclass
from datetime import date

from returns.pipeline import is_successful
from returns.result import Failure, Result, Success

from app.modules.academic.application.errors import (
    CalendarConflict,
    CalendarError,
    CalendarNotFound,
)
from app.modules.academic.domain.entities import Semester
from app.modules.academic.domain.repositories import (
    AcademicYearRepository,
    CalendarStorageConflict,
    SemesterRepository,
)
from app.modules.academic.domain.types import SemesterStatus


@dataclass(frozen=True, slots=True)
class UpdateSemester:
    id: str
    semester_no: int | None = None
    name: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    status: SemesterStatus | None = None


class UpdateSemesterHandler:
    def __init__(
        self, semesters: SemesterRepository, years: AcademicYearRepository
    ) -> None:
        self.semesters = semesters
        self.years = years

    def handle(self, command: UpdateSemester) -> Result[Semester, CalendarError]:
        existing = self.semesters.get_by_id(command.id)
        if existing is None:
            return Failure(CalendarNotFound("Semester"))
        year = self.years.get_by_id(existing.academic_year_id)
        if year is None:
            return Failure(CalendarNotFound("Academic year"))
        revised = existing.revise(
            year,
            semester_no=command.semester_no,
            name=command.name,
            start_date=command.start_date,
            end_date=command.end_date,
            status=command.status,
        )
        if not is_successful(revised):
            return Failure(CalendarConflict(str(revised.failure())))
        return self._save(revised.unwrap(), existing)

    def _save(
        self, semester: Semester, existing: Semester
    ) -> Result[Semester, CalendarError]:
        if (
            semester.semester_no != existing.semester_no
            and self.semesters.get_by_academic_year_and_number(
                semester.academic_year_id, semester.semester_no
            )
        ):
            return Failure(
                CalendarConflict("Semester number already exists in this year")
            )
        try:
            return Success(self.semesters.update(semester))
        except CalendarStorageConflict:
            return Failure(CalendarConflict("Semester conflicts with existing data"))
