from app.modules.academic.domain.entities import Curriculum
from app.modules.academic.domain.repositories import (
    CurriculumRepository,
)
from app.modules.academic.domain.types import CurriculumStatus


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
