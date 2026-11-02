from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.academic.application.errors import CalendarNotFound
from app.modules.academic.domain.entities import Semester
from app.modules.academic.domain.repositories import SemesterRepository


@dataclass(frozen=True, slots=True)
class GetSemester:
    id: str


class GetSemesterHandler:
    def __init__(self, semesters: SemesterRepository) -> None:
        self.semesters = semesters

    def handle(self, query: GetSemester) -> Result[Semester, CalendarNotFound]:
        semester = self.semesters.get_by_id(query.id)
        return (
            Success(semester)
            if semester is not None
            else Failure(CalendarNotFound("Semester"))
        )
