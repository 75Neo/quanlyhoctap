from datetime import UTC, datetime
from uuid import uuid4

from app.modules.academic.application.contracts import CreateCurriculumRequest
from app.modules.academic.application.use_cases.errors import (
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
from app.shared.result import Err, Ok, Result


class CreateCurriculumUseCase:
    def __init__(self, curriculums: CurriculumRepository) -> None:
        self.curriculums = curriculums

    def execute(
        self, request: CreateCurriculumRequest
    ) -> Result[Curriculum, CurriculumError]:
        if self.curriculums.get_by_code(request.code) is not None:
            return Err(CurriculumCodeAlreadyExists())

        now = datetime.now(UTC)
        checked = Curriculum(
            id=str(uuid4()),
            code=request.code,
            name=request.name,
            version_no=1,
            total_credits=0,
            status=CurriculumStatus.DRAFT,
            created_at=now,
            updated_at=now,
        ).validate()
        return checked.map_error(lambda error: CurriculumConflict(str(error))).and_then(
            self._save
        )

    def _save(self, curriculum: Curriculum) -> Result[Curriculum, CurriculumError]:
        try:
            return Ok(self.curriculums.add(curriculum))
        except CurriculumStorageConflict:
            return Err(CurriculumCodeAlreadyExists())
