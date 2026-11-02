from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.academic.application.commands.curriculums.curriculum_course_rules import (
    CurriculumCoursesService,
)
from app.modules.academic.application.errors import (
    CurriculumConflict,
    CurriculumError,
    CurriculumNotFound,
)
from app.modules.academic.domain.entities import Curriculum, CurriculumCourse
from app.modules.academic.domain.repositories import (
    CurriculumStorageConflict,
)


@dataclass(frozen=True, slots=True)
class RemoveCurriculumCourse:
    curriculum_id: str
    course_id: str


class RemoveCurriculumCourseHandler(CurriculumCoursesService):
    def handle(self, command: RemoveCurriculumCourse) -> Result[None, CurriculumError]:
        return self._draft(command.curriculum_id).bind(
            lambda curriculum: self._remove(curriculum, command.course_id)
        )

    def _remove(
        self, curriculum: Curriculum, course_id: str
    ) -> Result[None, CurriculumError]:
        curriculum_id = curriculum.id
        link = self.curriculums.get_course(curriculum_id, course_id)
        if link is None:
            return Failure(CurriculumNotFound("Curriculum course"))
        remaining = [
            item.course_id
            for item in self.curriculums.list_courses(curriculum_id)
            if item.course_id != course_id
        ]
        return self._recalculate(curriculum, remaining).bind(
            lambda revised: self._delete(link, revised)
        )

    def _delete(
        self, link: CurriculumCourse, revised: Curriculum
    ) -> Result[None, CurriculumError]:
        try:
            self.curriculums.remove_course(link, revised)
            return Success(None)
        except CurriculumStorageConflict as error:
            return Failure(
                CurriculumConflict(
                    str(error) or "Curriculum course conflicts with existing data"
                )
            )
