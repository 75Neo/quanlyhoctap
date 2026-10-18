from app.modules.course.domain.enums import CourseStatus
from app.modules.course.domain.repositories import CourseRepository
from app.modules.curriculum.application.dto import UpdateCurriculumRequest
from app.modules.curriculum.application.errors import (
    CurriculumCodeAlreadyExists,
    CurriculumConflict,
    CurriculumError,
    CurriculumNotFound,
)
from app.modules.curriculum.domain.entities import Curriculum
from app.modules.curriculum.domain.enums import CurriculumStatus
from app.modules.curriculum.domain.repositories import (
    CurriculumRepository,
    CurriculumStorageConflict,
)
from app.shared.result import Err, Ok, Result


class UpdateCurriculumUseCase:
    def __init__(
        self, curriculums: CurriculumRepository, courses: CourseRepository
    ) -> None:
        self.curriculums = curriculums
        self.courses = courses

    def execute(
        self, request: UpdateCurriculumRequest
    ) -> Result[Curriculum, CurriculumError]:
        current = self.curriculums.get_by_id(request.id)
        if current is None:
            return Err(CurriculumNotFound())
        total_credits: int | None = None
        if (
            request.status is CurriculumStatus.ACTIVE
            and current.status is CurriculumStatus.DRAFT
        ):
            total_credits = 0
            for link in self.curriculums.list_courses(request.id):
                course = self.courses.get_by_id(link.course_id)
                if course is None or course.status is not CourseStatus.ACTIVE:
                    return Err(
                        CurriculumConflict(
                            "All curriculum courses must be active and available"
                        )
                    )
                total_credits += course.credits
        result = current.revise(
            code=request.code,
            name=request.name,
            status=request.status,
            total_credits=total_credits,
        )
        return result.map_error(lambda error: CurriculumConflict(str(error))).and_then(
            lambda revised: self._save(revised, current)
        )

    def _save(
        self, revised: Curriculum, current: Curriculum
    ) -> Result[Curriculum, CurriculumError]:
        if revised.code != current.code and self.curriculums.get_by_code(revised.code):
            return Err(CurriculumCodeAlreadyExists())
        try:
            return Ok(self.curriculums.update(revised))
        except CurriculumStorageConflict:
            return Err(CurriculumConflict("Curriculum conflicts with existing data"))
