from datetime import UTC, datetime
from uuid import uuid4

from app.modules.curriculum.application.dto import CreateCurriculumRequest
from app.modules.curriculum.application.errors import CurriculumCodeAlreadyExists
from app.modules.curriculum.domain.entities import Curriculum
from app.modules.curriculum.domain.enums import CurriculumStatus
from app.modules.curriculum.domain.repositories import CurriculumRepository
from app.shared.result import Err, Ok, Result


class CreateCurriculumUseCase:
    def __init__(self, curriculums: CurriculumRepository) -> None:
        self.curriculums = curriculums

    def execute(
        self, request: CreateCurriculumRequest
    ) -> Result[Curriculum, CurriculumCodeAlreadyExists]:
        if self.curriculums.get_by_code(request.code) is not None:
            return Err(CurriculumCodeAlreadyExists())

        now = datetime.now(UTC)
        curriculum = Curriculum(
            id=str(uuid4()),
            code=request.code,
            name=request.name,
            version_no=1,
            total_credits=0,
            status=CurriculumStatus.DRAFT,
            created_at=now,
            updated_at=now,
        )
        saved = self.curriculums.add(curriculum)
        if saved is None:
            return Err(CurriculumCodeAlreadyExists())
        return Ok(saved)
