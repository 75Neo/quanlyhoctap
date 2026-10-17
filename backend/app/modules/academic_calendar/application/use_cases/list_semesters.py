from app.modules.academic_calendar.domain.entities import Semester
from app.modules.academic_calendar.domain.enums import SemesterStatus
from app.modules.academic_calendar.domain.repositories import SemesterRepository


class ListSemestersUseCase:
    def __init__(self, semesters: SemesterRepository) -> None:
        self.semesters = semesters

    def execute(
        self,
        page: int,
        limit: int,
        academic_year_id: str | None = None,
        status: SemesterStatus | None = None,
    ) -> tuple[list[Semester], int]:
        filter_status = status.value if status is not None else None
        return (
            self.semesters.list_page(page, limit, academic_year_id, filter_status),
            self.semesters.count(academic_year_id, filter_status),
        )
