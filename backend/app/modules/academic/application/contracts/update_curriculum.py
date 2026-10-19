from dataclasses import dataclass

from app.modules.academic.domain.types import CurriculumStatus


@dataclass(frozen=True, slots=True)
class UpdateCurriculumRequest:
    id: str
    code: str | None = None
    name: str | None = None
    status: CurriculumStatus | None = None
