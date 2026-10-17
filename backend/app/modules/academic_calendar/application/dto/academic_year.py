from dataclasses import dataclass
from datetime import date

from app.modules.academic_calendar.domain.enums import AcademicYearStatus


@dataclass(frozen=True, slots=True)
class CreateAcademicYearRequest:
    code: str
    start_year: int
    end_year: int
    start_date: date
    end_date: date


@dataclass(frozen=True, slots=True)
class UpdateAcademicYearRequest:
    id: str
    code: str | None = None
    start_year: int | None = None
    end_year: int | None = None
    start_date: date | None = None
    end_date: date | None = None
    status: AcademicYearStatus | None = None
