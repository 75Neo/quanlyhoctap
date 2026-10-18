from app.modules.academic_calendar.application.dto import UpdateSemesterRequest
from app.modules.academic_calendar.application.errors import (
    CalendarConflict,
    CalendarError,
    CalendarNotFound,
)
from app.modules.academic_calendar.domain.entities import Semester
from app.modules.academic_calendar.domain.repositories import (
    AcademicYearRepository,
    CalendarStorageConflict,
    SemesterRepository,
)
from app.shared.result import Err, Ok, Result


class UpdateSemesterUseCase:
    def __init__(
        self, semesters: SemesterRepository, years: AcademicYearRepository
    ) -> None:
        self.semesters = semesters
        self.years = years

    def execute(
        self, request: UpdateSemesterRequest
    ) -> Result[Semester, CalendarError]:
        existing = self.semesters.get_by_id(request.id)
        if existing is None:
            return Err(CalendarNotFound("Semester"))
        year = self.years.get_by_id(existing.academic_year_id)
        if year is None:
            return Err(CalendarNotFound("Academic year"))
        revised = existing.revise(
            year,
            semester_no=request.semester_no,
            name=request.name,
            start_date=request.start_date,
            end_date=request.end_date,
            status=request.status,
        )
        return revised.map_error(lambda error: CalendarConflict(str(error))).and_then(
            lambda semester: self._save(semester, existing)
        )

    def _save(
        self, semester: Semester, existing: Semester
    ) -> Result[Semester, CalendarError]:
        if (
            semester.semester_no != existing.semester_no
            and self.semesters.get_by_academic_year_and_number(
                semester.academic_year_id, semester.semester_no
            )
        ):
            return Err(CalendarConflict("Semester number already exists in this year"))
        try:
            return Ok(self.semesters.update(semester))
        except CalendarStorageConflict:
            return Err(CalendarConflict("Semester conflicts with existing data"))
