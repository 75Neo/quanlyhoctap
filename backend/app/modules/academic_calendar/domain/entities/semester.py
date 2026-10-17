from dataclasses import dataclass
from datetime import date

from app.modules.academic_calendar.domain.enums import SemesterStatus


@dataclass
class Semester:
    id: str
    academic_year_id: str
    semester_no: int
    name: str
    start_date: date
    end_date: date
    status: SemesterStatus
