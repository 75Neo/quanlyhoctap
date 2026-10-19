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


class RemoveCurriculumCourseUseCase(CurriculumCoursesService):
    def execute(
        self, curriculum_id: str, course_id: str
    ) -> Result[None, CurriculumError]:
        return self._draft(curriculum_id).and_then(
            lambda curriculum: self._remove(curriculum, course_id)
        )

    def _remove(
        self, curriculum: Curriculum, course_id: str
    ) -> Result[None, CurriculumError]:
        curriculum_id = curriculum.id
        link = self.curriculums.get_course(curriculum_id, course_id)
        if link is None:
            return Err(CurriculumNotFound("Curriculum course"))
        remaining = [
            item.course_id
            for item in self.curriculums.list_courses(curriculum_id)
            if item.course_id != course_id
        ]
        return self._recalculate(curriculum, remaining).and_then(
            lambda revised: self._delete(link, revised)
        )

    def _delete(
        self, link: CurriculumCourse, revised: Curriculum
    ) -> Result[None, CurriculumError]:
        try:
            self.curriculums.remove_course(link, revised)
            return Ok(None)
        except CurriculumStorageConflict as error:
            return Err(
                CurriculumConflict(
                    str(error) or "Curriculum course conflicts with existing data"
                )
            )
