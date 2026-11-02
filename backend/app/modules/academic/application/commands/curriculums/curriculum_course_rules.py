"""Rules shared by the commands that edit a curriculum's course list."""

from typing import Protocol

from returns.result import Failure, Result, Success

from app.modules.academic.application.errors import (
    CurriculumConflict,
    CurriculumError,
    CurriculumNotFound,
)
from app.modules.academic.domain.entities import Curriculum, CurriculumCourse
from app.modules.academic.domain.repositories import (
    CourseRepository,
    CurriculumRepository,
)


class CurriculumCourseFields(Protocol):
    """Fields shared by the add and update curriculum course commands."""

    @property
    def curriculum_id(self) -> str: ...
    @property
    def course_id(self) -> str: ...
    @property
    def recommended_semester(self) -> int: ...
    @property
    def is_required(self) -> bool: ...
    @property
    def course_group(self) -> str: ...


class CurriculumCoursesService:
    def __init__(
        self, curriculums: CurriculumRepository, courses: CourseRepository
    ) -> None:
        self.curriculums = curriculums
        self.courses = courses

    def _draft(self, id: str) -> Result[Curriculum, CurriculumError]:
        curriculum = self.curriculums.get_by_id(id)
        if curriculum is None:
            return Failure(CurriculumNotFound())
        return (
            curriculum.ensure_draft()
            .alt(lambda error: CurriculumConflict(str(error)))
            .map(lambda _: curriculum)
        )

    def _validated_link(
        self, request: CurriculumCourseFields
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
            .alt(lambda error: CurriculumConflict(str(error)))
        )

    def _recalculate(
        self, curriculum: Curriculum, course_ids: list[str]
    ) -> Result[Curriculum, CurriculumError]:
        return self._total(course_ids).bind(
            lambda total: curriculum.revise(
                total_credits=total, courses_changed=True
            ).alt(lambda error: CurriculumConflict(str(error)))
        )

    def _total(self, course_ids: list[str]) -> Result[int, CurriculumError]:
        total = 0
        for id in course_ids:
            course = self.courses.get_by_id(id)
            if course is None:
                return Failure(
                    CurriculumConflict("Curriculum references a missing course")
                )
            total += course.credits
        if total > 32767:
            return Failure(
                CurriculumConflict("Curriculum credits exceed the allowed range")
            )
        return Success(total)
