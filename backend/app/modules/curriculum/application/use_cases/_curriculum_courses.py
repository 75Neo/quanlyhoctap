from app.modules.course.domain.repositories import CourseRepository
from app.modules.curriculum.application.dto import CurriculumCourseRequest
from app.modules.curriculum.application.errors import (
    CurriculumConflict,
    CurriculumError,
    CurriculumNotFound,
)
from app.modules.curriculum.domain.entities import Curriculum, CurriculumCourse
from app.modules.curriculum.domain.repositories import (
    CurriculumRepository,
)
from app.shared.result import Err, Ok, Result


class CurriculumCoursesService:
    def __init__(
        self, curriculums: CurriculumRepository, courses: CourseRepository
    ) -> None:
        self.curriculums = curriculums
        self.courses = courses

    def _draft(self, id: str) -> Result[Curriculum, CurriculumError]:
        curriculum = self.curriculums.get_by_id(id)
        if curriculum is None:
            return Err(CurriculumNotFound())
        return (
            curriculum.ensure_draft()
            .map_error(lambda error: CurriculumConflict(str(error)))
            .map(lambda _: curriculum)
        )

    def _validated_link(
        self, request: CurriculumCourseRequest
    ) -> Result[CurriculumCourse, CurriculumError]:
        return (
            CurriculumCourse(
                request.curriculum_id,
                request.course_id,
                request.recommended_semester,
                request.is_required,
                request.course_group,
            )
            .validate()
            .map_error(lambda error: CurriculumConflict(str(error)))
        )

    def _recalculate(
        self, curriculum: Curriculum, course_ids: list[str]
    ) -> Result[Curriculum, CurriculumError]:
        return self._total(course_ids).and_then(
            lambda total: curriculum.revise(
                total_credits=total, courses_changed=True
            ).map_error(lambda error: CurriculumConflict(str(error)))
        )

    def _total(self, course_ids: list[str]) -> Result[int, CurriculumError]:
        total = 0
        for id in course_ids:
            course = self.courses.get_by_id(id)
            if course is None:
                return Err(CurriculumConflict("Curriculum references a missing course"))
            total += course.credits
        if total > 32767:
            return Err(
                CurriculumConflict("Curriculum credits exceed the allowed range")
            )
        return Ok(total)
