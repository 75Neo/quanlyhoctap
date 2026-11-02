from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date
from typing import TYPE_CHECKING

from returns.pipeline import is_successful
from returns.result import Failure, Result, Success

from app.modules.academic.domain.entities.errors import CalendarRuleViolation
from app.modules.academic.domain.types import SemesterStatus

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

    def validate(self) -> Result[Semester, CalendarRuleViolation]:
        if self.semester_no < 1:
            return Failure(CalendarRuleViolation("Semester number must be positive"))
        if not self.name.strip():
            return Failure(CalendarRuleViolation("Semester name cannot be blank"))
        if self.start_date >= self.end_date:
            return Failure(
                CalendarRuleViolation("Semester start_date must precede end_date")
            )
        return Success(self)

    def ensure_within(self, year: AcademicYear) -> Result[None, CalendarRuleViolation]:
        if self.start_date < year.start_date or self.end_date > year.end_date:
            return Failure(
                CalendarRuleViolation(
                    "Semester dates must fall within the academic year"
                )
            )
        return Success(None)

    def revise(
        self,
        year: AcademicYear,
        *,
        semester_no: int | None = None,
        name: str | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        status: SemesterStatus | None = None,
    ) -> Result[Semester, CalendarRuleViolation]:
        updated = replace(
            self,
            semester_no=self.semester_no if semester_no is None else semester_no,
            name=self.name if name is None else name,
            start_date=self.start_date if start_date is None else start_date,
            end_date=self.end_date if end_date is None else end_date,
            status=self.status if status is None else status,
        )
        checked = updated.validate()
        if not is_successful(checked):
            return checked
        within = updated.ensure_within(year)
        if not is_successful(within):
            return within.map(lambda _: updated)
        order = list(SemesterStatus)
        if order.index(updated.status) not in (
            order.index(self.status),
            order.index(self.status) + 1,
        ):
            return Failure(CalendarRuleViolation("Invalid semester status transition"))
        return Success(updated)
