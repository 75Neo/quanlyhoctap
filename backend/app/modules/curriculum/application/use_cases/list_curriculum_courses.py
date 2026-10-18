from app.modules.curriculum.application.errors import (
    CurriculumError,
    CurriculumNotFound,
)
from app.modules.curriculum.domain.entities import CurriculumCourse
from app.modules.curriculum.domain.repositories import (
    CurriculumRepository,
)
from app.shared.result import Err, Ok, Result


class ListCurriculumCoursesUseCase:
    def __init__(self, curriculums: CurriculumRepository) -> None:
        self.curriculums = curriculums

    def execute(
        self, curriculum_id: str
    ) -> Result[list[CurriculumCourse], CurriculumError]:
        if self.curriculums.get_by_id(curriculum_id) is None:
            return Err(CurriculumNotFound())
        return Ok(self.curriculums.list_courses(curriculum_id))
