from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.academic.application.errors import CurriculumError, CurriculumNotFound
from app.modules.academic.domain.entities import Curriculum
from app.modules.academic.domain.repositories import (
    CurriculumRepository,
)


@dataclass(frozen=True, slots=True)
class GetCurriculum:
    id: str


class GetCurriculumHandler:
    def __init__(self, curriculums: CurriculumRepository) -> None:
        self.curriculums = curriculums

    def handle(self, query: GetCurriculum) -> Result[Curriculum, CurriculumError]:
        curriculum = self.curriculums.get_by_id(query.id)
        return (
            Success(curriculum)
            if curriculum is not None
            else Failure(CurriculumNotFound())
        )
