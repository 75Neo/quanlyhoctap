from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date
from typing import TYPE_CHECKING

from app.modules.academic_calendar.domain.enums import SemesterStatus
from app.modules.academic_calendar.domain.errors import CalendarRuleViolation

if TYPE_CHECKING:
    from .academic_year import AcademicYear


@dataclass
class Semester:
    id: str
    academic_year_id: str
    semester_no: int
    name: str
    start_date: date
    end_date: date
    status: SemesterStatus

    def __post_init__(self) -> None:
        if self.semester_no < 1:
            raise CalendarRuleViolation("Semester number must be positive")
        if not self.name.strip():
            raise CalendarRuleViolation("Semester name cannot be blank")
        if self.start_date >= self.end_date:
            raise CalendarRuleViolation("Semester start_date must precede end_date")

    def ensure_within(self, year: AcademicYear) -> None:
        if self.start_date < year.start_date or self.end_date > year.end_date:
            raise CalendarRuleViolation(
                "Semester dates must fall within the academic year"
            )

    def revise(
        self,
        year: AcademicYear,
        *,
        semester_no: int | None = None,
        name: str | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        status: SemesterStatus | None = None,
    ) -> Semester:
        updated = replace(
            self,
            semester_no=self.semester_no if semester_no is None else semester_no,
            name=self.name if name is None else name,
            start_date=self.start_date if start_date is None else start_date,
            end_date=self.end_date if end_date is None else end_date,
            status=self.status if status is None else status,
        )
        updated.ensure_within(year)
        order = list(SemesterStatus)
        if order.index(updated.status) not in (
            order.index(self.status),
            order.index(self.status) + 1,
        ):
            raise CalendarRuleViolation("Invalid semester status transition")
        return updated
