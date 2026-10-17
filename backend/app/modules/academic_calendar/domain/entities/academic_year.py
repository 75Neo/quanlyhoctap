from dataclasses import dataclass
from datetime import date

from app.modules.academic_calendar.domain.enums import AcademicYearStatus


@dataclass
class AcademicYear:
    id: str
    code: str
    start_year: int
    end_year: int
    start_date: date
    end_date: date
    status: AcademicYearStatus
