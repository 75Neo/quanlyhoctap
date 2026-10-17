from uuid import uuid4

from app.modules.academic_calendar.application.dto import CreateSemesterRequest
from app.modules.academic_calendar.application.errors import (
    CalendarConflict,
    CalendarError,
    CalendarNotFound,
)
from app.modules.academic_calendar.domain.entities import Semester
from app.modules.academic_calendar.domain.errors import CalendarRuleViolation
from app.modules.academic_calendar.domain.repositories import (
    AcademicYearRepository,
    CalendarStorageConflict,
    SemesterRepository,
)
from app.shared.result import Err, Ok, Result


class CreateSemesterUseCase:
    def __init__(
        self, semesters: SemesterRepository, years: AcademicYearRepository
    ) -> None:
        self.semesters = semesters
        self.years = years

    def execute(
        self, request: CreateSemesterRequest
    ) -> Result[Semester, CalendarError]:
        year = self.years.get_by_id(request.academic_year_id)
        if year is None:
            return Err(CalendarNotFound("Academic year"))
        try:
            semester = year.plan_semester(
                id=str(uuid4()),
                semester_no=request.semester_no,
                name=request.name,
                start_date=request.start_date,
                end_date=request.end_date,
            )
        except CalendarRuleViolation as error:
            return Err(CalendarConflict(str(error)))
        if self.semesters.get_by_academic_year_and_number(
            semester.academic_year_id, semester.semester_no
        ):
            return Err(CalendarConflict("Semester number already exists in this year"))
        try:
            return Ok(self.semesters.add(semester))
        except CalendarStorageConflict:
            return Err(CalendarConflict("Semester conflicts with existing data"))
