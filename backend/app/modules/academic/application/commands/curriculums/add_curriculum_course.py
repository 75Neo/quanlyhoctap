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
from app.modules.academic.domain.types import CourseStatus


@dataclass(frozen=True, slots=True)
class AddCurriculumCourse:
    curriculum_id: str
    course_id: str
    recommended_semester: int
    is_required: bool
    course_group: str = ""


class AddCurriculumCourseHandler(CurriculumCoursesService):
    def handle(
        self, command: AddCurriculumCourse
    ) -> Result[CurriculumCourse, CurriculumError]:
        return self._draft(command.curriculum_id).bind(
            lambda curriculum: self._add(command, curriculum)
        )

    def _add(
        self, request: CurriculumCourseFields, curriculum: Curriculum
    ) -> Result[CurriculumCourse, CurriculumError]:
        course = self.courses.get_by_id(request.course_id)
        if course is None:
            return Failure(CurriculumNotFound("Course"))
        if course.status is not CourseStatus.ACTIVE:
            return Failure(CurriculumConflict("Only active courses can be included"))
        links = self.curriculums.list_courses(request.curriculum_id)
        if any(link.course_id == request.course_id for link in links):
            return Failure(
                CurriculumConflict("Course already belongs to this curriculum")
            )
        return self._validated_link(request).bind(
            lambda link: self._recalculate(
                curriculum, [item.course_id for item in links] + [course.id]
            ).bind(lambda revised: self._save(link, revised))
        )

    def _save(
        self, link: CurriculumCourse, revised: Curriculum
    ) -> Result[CurriculumCourse, CurriculumError]:
        try:
            return Success(self.curriculums.add_course(link, revised))
        except CurriculumStorageConflict as error:
            return Failure(
                CurriculumConflict(
                    str(error) or "Course inclusion conflicts with existing data"
                )
            )
