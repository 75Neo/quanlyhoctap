from dataclasses import dataclass
from datetime import date
from uuid import uuid4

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


@dataclass(frozen=True, slots=True)
class CreateSemester:
    academic_year_id: str
    semester_no: int
    name: str
    start_date: date
    end_date: date


class CreateSemesterHandler:
    def __init__(
        self, semesters: SemesterRepository, years: AcademicYearRepository
    ) -> None:
        self.semesters = semesters
        self.years = years

    def handle(self, command: CreateSemester) -> Result[Semester, CalendarError]:
        year = self.years.get_by_id(command.academic_year_id)
        if year is None:
            return Failure(CalendarNotFound("Academic year"))
        planned = year.plan_semester(
            id=str(uuid4()),
            semester_no=command.semester_no,
            name=command.name,
            start_date=command.start_date,
            end_date=command.end_date,
        )
        if not is_successful(planned):
            return Failure(CalendarConflict(str(planned.failure())))
        return self._save(planned.unwrap())

    def _save(self, semester: Semester) -> Result[Semester, CalendarError]:
        if self.semesters.get_by_academic_year_and_number(
            semester.academic_year_id, semester.semester_no
        ):
            return Failure(
                CalendarConflict("Semester number already exists in this year")
            )
        try:
            return Success(self.semesters.add(semester))
        except CalendarStorageConflict:
            return Failure(CalendarConflict("Semester conflicts with existing data"))
