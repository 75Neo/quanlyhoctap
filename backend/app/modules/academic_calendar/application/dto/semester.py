from dataclasses import dataclass
from datetime import date

from app.modules.academic_calendar.domain.enums import SemesterStatus


@dataclass(frozen=True, slots=True)
class CreateSemesterRequest:
    academic_year_id: str
    semester_no: int
    name: str
    start_date: date
    end_date: date


@dataclass(frozen=True, slots=True)
class UpdateSemesterRequest:
    id: str
    semester_no: int | None = None
    name: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    status: SemesterStatus | None = None
