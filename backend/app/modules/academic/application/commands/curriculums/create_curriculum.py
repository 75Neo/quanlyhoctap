from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import uuid4

from returns.pipeline import is_successful
from returns.result import Failure, Result, Success

from app.modules.academic.application.errors import (
    CurriculumCodeAlreadyExists,
    CurriculumConflict,
    CurriculumError,
)
from app.modules.academic.domain.entities import Curriculum
from app.modules.academic.domain.repositories import (
    CurriculumRepository,
    CurriculumStorageConflict,
)
from app.modules.academic.domain.types import CurriculumStatus


@dataclass(frozen=True, slots=True)
class CreateCurriculum:
    code: str
    name: str


class CreateCurriculumHandler:
    def __init__(self, curriculums: CurriculumRepository) -> None:
        self.curriculums = curriculums

    def handle(self, command: CreateCurriculum) -> Result[Curriculum, CurriculumError]:
        if self.curriculums.get_by_code(command.code) is not None:
            return Failure(CurriculumCodeAlreadyExists())

        now = datetime.now(UTC)
        checked = Curriculum(
            id=str(uuid4()),
            code=command.code,
            name=command.name,
            version_no=1,
            total_credits=0,
            status=CurriculumStatus.DRAFT,
            created_at=now,
            updated_at=now,
        ).validate()
        if not is_successful(checked):
            return Failure(CurriculumConflict(str(checked.failure())))
        return self._save(checked.unwrap())

    def _save(self, curriculum: Curriculum) -> Result[Curriculum, CurriculumError]:
        try:
            return Success(self.curriculums.add(curriculum))
        except CurriculumStorageConflict:
            return Failure(CurriculumCodeAlreadyExists())
