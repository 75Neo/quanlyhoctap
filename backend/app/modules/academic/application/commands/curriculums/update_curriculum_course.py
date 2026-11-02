from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.academic.application.commands.curriculums.curriculum_course_rules import (
    CurriculumCourseFields,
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
class UpdateCurriculumCourse:
    curriculum_id: str
    course_id: str
    recommended_semester: int
    is_required: bool
    course_group: str = ""


class UpdateCurriculumCourseHandler(CurriculumCoursesService):
    def handle(
        self, command: UpdateCurriculumCourse
    ) -> Result[CurriculumCourse, CurriculumError]:
        return self._draft(command.curriculum_id).bind(
            lambda curriculum: self._update(command, curriculum)
        )

    def _update(
        self, request: CurriculumCourseFields, curriculum: Curriculum
    ) -> Result[CurriculumCourse, CurriculumError]:
        current = self.curriculums.get_course(request.curriculum_id, request.course_id)
        if current is None:
            return Failure(CurriculumNotFound("Curriculum course"))
        return self._validated_link(request).bind(
            lambda link: self._recalculate(
                curriculum,
                [
                    item.course_id
                    for item in self.curriculums.list_courses(request.curriculum_id)
                ],
            ).bind(lambda revised: self._save(link, revised))
        )

    def _save(
        self, link: CurriculumCourse, revised: Curriculum
    ) -> Result[CurriculumCourse, CurriculumError]:
        try:
            return Success(self.curriculums.update_course(link, revised))
        except CurriculumStorageConflict as error:
            return Failure(
                CurriculumConflict(
                    str(error) or "Curriculum course conflicts with existing data"
                )
            )
