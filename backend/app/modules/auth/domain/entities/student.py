from dataclasses import dataclass
from datetime import date

from app.modules.auth.domain.enums import StudentStatus


@dataclass
class Student:
    user_id: str
    curriculum_id: str
    student_code: str
    enrollment_date: date
    student_status: StudentStatus
