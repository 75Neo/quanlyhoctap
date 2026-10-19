from app.modules.academic.application.use_cases.errors import (
    CurriculumError,
    CurriculumNotFound,
)
from app.modules.academic.domain.entities import Curriculum
from app.modules.academic.domain.repositories import (
    CurriculumRepository,
)
from app.shared.result import Err, Ok, Result


class GetCurriculumUseCase:
    def __init__(self, curriculums: CurriculumRepository) -> None:
        self.curriculums = curriculums

    def execute(self, id: str) -> Result[Curriculum, CurriculumError]:
        curriculum = self.curriculums.get_by_id(id)
        return Ok(curriculum) if curriculum is not None else Err(CurriculumNotFound())
