from typing import Protocol

from app.modules.academic.application.use_cases.errors import (
    CurriculumConflict,
    CurriculumError,
    CurriculumNotFound,
)
from app.modules.academic.domain.repositories import (
    CurriculumRepository,
    CurriculumStorageConflict,
)
from app.modules.academic.domain.types import CurriculumStatus
from app.shared.result import Err, Ok, Result


class StudentCurriculumUsage(Protocol):
    def has_students_in_curriculum(self, curriculum_id: str) -> bool: ...


class DeleteCurriculumUseCase:
    def __init__(
        self, curriculums: CurriculumRepository, students: StudentCurriculumUsage
    ) -> None:
        self.curriculums = curriculums
        self.students = students

    def execute(self, id: str) -> Result[None, CurriculumError]:
        curriculum = self.curriculums.get_by_id(id)
        if curriculum is None:
            return Err(CurriculumNotFound())
        if curriculum.status is not CurriculumStatus.DRAFT:
            return Err(CurriculumConflict("Only draft curriculums can be deleted"))
        if self.students.has_students_in_curriculum(id):
            return Err(CurriculumConflict("Curriculum is assigned to students"))
        if self.curriculums.list_courses(id):
            return Err(CurriculumConflict("Remove curriculum courses before deleting"))
        try:
            self.curriculums.remove(curriculum)
            return Ok(None)
        except CurriculumStorageConflict:
            return Err(CurriculumConflict("Curriculum is referenced by other records"))
