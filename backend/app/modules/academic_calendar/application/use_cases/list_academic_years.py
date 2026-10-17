from app.modules.academic_calendar.domain.entities import AcademicYear
from app.modules.academic_calendar.domain.enums import AcademicYearStatus
from app.modules.academic_calendar.domain.repositories import AcademicYearRepository


class ListAcademicYearsUseCase:
    def __init__(self, years: AcademicYearRepository) -> None:
        self.years = years

    def execute(
        self, page: int, limit: int, status: AcademicYearStatus | None = None
    ) -> tuple[list[AcademicYear], int]:
        filter_status = status.value if status is not None else None
        return self.years.list_page(page, limit, filter_status), self.years.count(
            filter_status
        )
