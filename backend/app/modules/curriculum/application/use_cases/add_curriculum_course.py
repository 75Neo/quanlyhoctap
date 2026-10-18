from app.modules.course.domain.enums import CourseStatus
from app.modules.curriculum.application.dto import CurriculumCourseRequest
from app.modules.curriculum.application.errors import (
    CurriculumConflict,
    CurriculumError,
    CurriculumNotFound,
)
from app.modules.curriculum.domain.entities import Curriculum, CurriculumCourse
from app.modules.curriculum.domain.repositories import (
    CurriculumStorageConflict,
)
from app.shared.result import Err, Ok, Result

from ._curriculum_courses import CurriculumCoursesService


class AddCurriculumCourseUseCase(CurriculumCoursesService):
    def execute(
        self, request: CurriculumCourseRequest
    ) -> Result[CurriculumCourse, CurriculumError]:
        return self._draft(request.curriculum_id).and_then(
            lambda curriculum: self._add(request, curriculum)
        )

    def _add(
        self, request: CurriculumCourseRequest, curriculum: Curriculum
    ) -> Result[CurriculumCourse, CurriculumError]:
        course = self.courses.get_by_id(request.course_id)
        if course is None:
            return Err(CurriculumNotFound("Course"))
        if course.status is not CourseStatus.ACTIVE:
            return Err(CurriculumConflict("Only active courses can be included"))
        links = self.curriculums.list_courses(request.curriculum_id)
        if any(link.course_id == request.course_id for link in links):
            return Err(CurriculumConflict("Course already belongs to this curriculum"))
        return self._validated_link(request).and_then(
            lambda link: self._recalculate(
                curriculum, [item.course_id for item in links] + [course.id]
            ).and_then(lambda revised: self._save(link, revised))
        )

    def _save(
        self, link: CurriculumCourse, revised: Curriculum
    ) -> Result[CurriculumCourse, CurriculumError]:
        try:
            return Ok(self.curriculums.add_course(link, revised))
        except CurriculumStorageConflict as error:
            return Err(
                CurriculumConflict(
                    str(error) or "Course inclusion conflicts with existing data"
                )
            )
