from app.modules.course.domain.enums import CourseStatus
from app.modules.course.domain.repositories import CourseRepository
from app.modules.curriculum.application.dto import CurriculumCourseRequest
from app.modules.curriculum.application.errors import (
    CurriculumConflict,
    CurriculumError,
    CurriculumNotFound,
)
from app.modules.curriculum.domain.entities import Curriculum, CurriculumCourse
from app.modules.curriculum.domain.errors import CurriculumRuleViolation
from app.modules.curriculum.domain.repositories import (
    CurriculumRepository,
    CurriculumStorageConflict,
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
        try:
            curriculum.ensure_draft()
        except CurriculumRuleViolation as error:
            return Err(CurriculumConflict(str(error)))
        return Ok(curriculum)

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


class ListCurriculumCoursesUseCase:
    def __init__(self, curriculums: CurriculumRepository) -> None:
        self.curriculums = curriculums

    def execute(
        self, curriculum_id: str
    ) -> Result[list[CurriculumCourse], CurriculumError]:
        if self.curriculums.get_by_id(curriculum_id) is None:
            return Err(CurriculumNotFound())
        return Ok(self.curriculums.list_courses(curriculum_id))


class AddCurriculumCourseUseCase(CurriculumCoursesService):
    def execute(
        self, request: CurriculumCourseRequest
    ) -> Result[CurriculumCourse, CurriculumError]:
        draft = self._draft(request.curriculum_id)
        if isinstance(draft, Err):
            return draft
        curriculum = draft.value
        course = self.courses.get_by_id(request.course_id)
        if course is None:
            return Err(CurriculumNotFound("Course"))
        if course.status is not CourseStatus.ACTIVE:
            return Err(CurriculumConflict("Only active courses can be included"))
        links = self.curriculums.list_courses(request.curriculum_id)
        if any(link.course_id == request.course_id for link in links):
            return Err(CurriculumConflict("Course already belongs to this curriculum"))
        try:
            link = CurriculumCourse(
                request.curriculum_id,
                request.course_id,
                request.recommended_semester,
                request.is_required,
                request.course_group,
            )
        except CurriculumRuleViolation as error:
            return Err(CurriculumConflict(str(error)))
        total_result = self._total([item.course_id for item in links] + [course.id])
        if isinstance(total_result, Err):
            return total_result
        try:
            revised = curriculum.revise(
                total_credits=total_result.value, courses_changed=True
            )
            return Ok(self.curriculums.add_course(link, revised))
        except (CurriculumRuleViolation, CurriculumStorageConflict) as error:
            return Err(
                CurriculumConflict(
                    str(error) or "Course inclusion conflicts with existing data"
                )
            )


class UpdateCurriculumCourseUseCase(CurriculumCoursesService):
    def execute(
        self, request: CurriculumCourseRequest
    ) -> Result[CurriculumCourse, CurriculumError]:
        draft = self._draft(request.curriculum_id)
        if isinstance(draft, Err):
            return draft
        curriculum = draft.value
        current = self.curriculums.get_course(request.curriculum_id, request.course_id)
        if current is None:
            return Err(CurriculumNotFound("Curriculum course"))
        try:
            link = CurriculumCourse(
                request.curriculum_id,
                request.course_id,
                request.recommended_semester,
                request.is_required,
                request.course_group,
            )
        except CurriculumRuleViolation as error:
            return Err(CurriculumConflict(str(error)))
        total_result = self._total(
            [
                item.course_id
                for item in self.curriculums.list_courses(request.curriculum_id)
            ]
        )
        if isinstance(total_result, Err):
            return total_result
        try:
            revised = curriculum.revise(
                total_credits=total_result.value, courses_changed=True
            )
            return Ok(self.curriculums.update_course(link, revised))
        except (CurriculumRuleViolation, CurriculumStorageConflict) as error:
            return Err(
                CurriculumConflict(
                    str(error) or "Curriculum course conflicts with existing data"
                )
            )


class RemoveCurriculumCourseUseCase(CurriculumCoursesService):
    def execute(
        self, curriculum_id: str, course_id: str
    ) -> Result[None, CurriculumError]:
        draft = self._draft(curriculum_id)
        if isinstance(draft, Err):
            return draft
        curriculum = draft.value
        link = self.curriculums.get_course(curriculum_id, course_id)
        if link is None:
            return Err(CurriculumNotFound("Curriculum course"))
        remaining = [
            item.course_id
            for item in self.curriculums.list_courses(curriculum_id)
            if item.course_id != course_id
        ]
        total_result = self._total(remaining)
        if isinstance(total_result, Err):
            return total_result
        try:
            revised = curriculum.revise(
                total_credits=total_result.value, courses_changed=True
            )
            self.curriculums.remove_course(link, revised)
            return Ok(None)
        except (CurriculumRuleViolation, CurriculumStorageConflict) as error:
            return Err(
                CurriculumConflict(
                    str(error) or "Curriculum course conflicts with existing data"
                )
            )
