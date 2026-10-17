from app.modules.academic_calendar.application.errors import CalendarNotFound
from app.modules.academic_calendar.domain.entities import Semester
from app.modules.academic_calendar.domain.repositories import SemesterRepository
from app.shared.result import Err, Ok, Result


class GetSemesterUseCase:
    def __init__(self, semesters: SemesterRepository) -> None:
        self.semesters = semesters

    def execute(self, id: str) -> Result[Semester, CalendarNotFound]:
        semester = self.semesters.get_by_id(id)
        return (
            Ok(semester) if semester is not None else Err(CalendarNotFound("Semester"))
        )
