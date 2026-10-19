from app.modules.academic.application.contracts import CurriculumCourseRequest
from app.modules.academic.application.use_cases.curriculums__curriculum_courses import (
    CurriculumCoursesService,
)
from app.modules.academic.application.use_cases.errors import (
    CurriculumConflict,
    CurriculumError,
    CurriculumNotFound,
)
from app.modules.academic.domain.entities import Curriculum, CurriculumCourse
from app.modules.academic.domain.repositories import (
    CurriculumStorageConflict,
)
from app.shared.result import Err, Ok, Result


class UpdateCurriculumCourseUseCase(CurriculumCoursesService):
    def execute(
        self, request: CurriculumCourseRequest
    ) -> Result[CurriculumCourse, CurriculumError]:
        return self._draft(request.curriculum_id).and_then(
            lambda curriculum: self._update(request, curriculum)
        )

    def _update(
        self, request: CurriculumCourseRequest, curriculum: Curriculum
    ) -> Result[CurriculumCourse, CurriculumError]:
        current = self.curriculums.get_course(request.curriculum_id, request.course_id)
        if current is None:
            return Err(CurriculumNotFound("Curriculum course"))
        return self._validated_link(request).and_then(
            lambda link: self._recalculate(
                curriculum,
                [
                    item.course_id
                    for item in self.curriculums.list_courses(request.curriculum_id)
                ],
            ).and_then(lambda revised: self._save(link, revised))
        )

    def _save(
        self, link: CurriculumCourse, revised: Curriculum
    ) -> Result[CurriculumCourse, CurriculumError]:
        try:
            return Ok(self.curriculums.update_course(link, revised))
        except CurriculumStorageConflict as error:
            return Err(
                CurriculumConflict(
                    str(error) or "Curriculum course conflicts with existing data"
                )
            )
