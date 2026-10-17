from dataclasses import dataclass
from datetime import datetime

from app.modules.curriculum.domain.enums import CurriculumStatus


@dataclass
class Curriculum:
    id: str
    code: str
    name: str
    version_no: int
    total_credits: int
    status: CurriculumStatus
    created_at: datetime
    updated_at: datetime
