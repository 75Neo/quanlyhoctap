from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.academic.application.errors import CurriculumError, CurriculumNotFound
from app.modules.academic.domain.entities import CurriculumCourse
from app.modules.academic.domain.repositories import (
    CurriculumRepository,
)


@dataclass(frozen=True, slots=True)
class ListCurriculumCourses:
    curriculum_id: str


class ListCurriculumCoursesHandler:
    def __init__(self, curriculums: CurriculumRepository) -> None:
        self.curriculums = curriculums

    def handle(
        self, query: ListCurriculumCourses
    ) -> Result[list[CurriculumCourse], CurriculumError]:
        if self.curriculums.get_by_id(query.curriculum_id) is None:
            return Failure(CurriculumNotFound())
        return Success(self.curriculums.list_courses(query.curriculum_id))
