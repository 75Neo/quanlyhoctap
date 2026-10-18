from app.modules.academic.domain.entities import Curriculum
from app.modules.academic.domain.enums import CurriculumStatus
from app.modules.academic.domain.repositories import (
    CurriculumRepository,
)


class ListCurriculumsUseCase:
    def __init__(self, curriculums: CurriculumRepository) -> None:
        self.curriculums = curriculums

    def execute(
        self, page: int, limit: int, status: CurriculumStatus | None = None
    ) -> tuple[list[Curriculum], int]:
        filter_status = status.value if status is not None else None
        return self.curriculums.list_page(
            page, limit, filter_status
        ), self.curriculums.count(filter_status)
