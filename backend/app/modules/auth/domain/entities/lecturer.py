from dataclasses import dataclass

from app.modules.auth.domain.types import LecturerStatus


@dataclass
class Lecturer:
    user_id: str
    lecturer_code: str
    academic_title: str
    lecturer_status: LecturerStatus
