from dataclasses import dataclass

from returns.pipeline import is_successful
from returns.result import Failure, Result, Success

from app.modules.academic.application.errors import (
    CurriculumCodeAlreadyExists,
    CurriculumConflict,
    CurriculumError,
    CurriculumNotFound,
)
from app.modules.academic.domain.entities import Curriculum
from app.modules.academic.domain.repositories import (
    CourseRepository,
    CurriculumRepository,
    CurriculumStorageConflict,
)
from app.modules.academic.domain.types import CourseStatus, CurriculumStatus


@dataclass(frozen=True, slots=True)
class UpdateCurriculum:
    id: str
    code: str | None = None
    name: str | None = None
    status: CurriculumStatus | None = None


class UpdateCurriculumHandler:
    def __init__(
        self, curriculums: CurriculumRepository, courses: CourseRepository
    ) -> None:
        self.curriculums = curriculums
        self.courses = courses

    def handle(self, command: UpdateCurriculum) -> Result[Curriculum, CurriculumError]:
        current = self.curriculums.get_by_id(command.id)
        if current is None:
            return Failure(CurriculumNotFound())
        total_credits: int | None = None
        if (
            command.status is CurriculumStatus.ACTIVE
            and current.status is CurriculumStatus.DRAFT
        ):
            total_credits = 0
            for link in self.curriculums.list_courses(command.id):
                course = self.courses.get_by_id(link.course_id)
                if course is None or course.status is not CourseStatus.ACTIVE:
                    return Failure(
                        CurriculumConflict(
                            "All curriculum courses must be active and available"
                        )
                    )
                total_credits += course.credits
        result = current.revise(
            code=command.code,
            name=command.name,
            status=command.status,
            total_credits=total_credits,
        )
        if not is_successful(result):
            return Failure(CurriculumConflict(str(result.failure())))
        return self._save(result.unwrap(), current)

    def _save(
        self, revised: Curriculum, current: Curriculum
    ) -> Result[Curriculum, CurriculumError]:
        if revised.code != current.code and self.curriculums.get_by_code(revised.code):
            return Failure(CurriculumCodeAlreadyExists())
        try:
            return Success(self.curriculums.update(revised))
        except CurriculumStorageConflict:
            return Failure(
                CurriculumConflict("Curriculum conflicts with existing data")
            )
