from dataclasses import dataclass
from typing import Protocol

from returns.result import Failure, Result, Success

from app.modules.academic.application.errors import (
    CurriculumConflict,
    CurriculumError,
    CurriculumNotFound,
)
from app.modules.academic.domain.repositories import (
    CurriculumRepository,
    CurriculumStorageConflict,
)
from app.modules.academic.domain.types import CurriculumStatus


class StudentCurriculumUsage(Protocol):
    def has_students_in_curriculum(self, curriculum_id: str) -> bool: ...


@dataclass(frozen=True, slots=True)
class DeleteCurriculum:
    id: str


class DeleteCurriculumHandler:
    def __init__(
        self, curriculums: CurriculumRepository, students: StudentCurriculumUsage
    ) -> None:
        self.curriculums = curriculums
        self.students = students

    def handle(self, command: DeleteCurriculum) -> Result[None, CurriculumError]:
        curriculum = self.curriculums.get_by_id(command.id)
        if curriculum is None:
            return Failure(CurriculumNotFound())
        if curriculum.status is not CurriculumStatus.DRAFT:
            return Failure(CurriculumConflict("Only draft curriculums can be deleted"))
        if self.students.has_students_in_curriculum(command.id):
            return Failure(CurriculumConflict("Curriculum is assigned to students"))
        if self.curriculums.list_courses(command.id):
            return Failure(
                CurriculumConflict("Remove curriculum courses before deleting")
            )
        try:
            self.curriculums.remove(curriculum)
            return Success(None)
        except CurriculumStorageConflict:
            return Failure(
                CurriculumConflict("Curriculum is referenced by other records")
            )
