from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import date

from returns.pipeline import is_successful
from returns.result import Failure, Result, Success

from app.modules.academic.domain.entities.errors import CalendarRuleViolation
from app.modules.academic.domain.entities.semester import Semester
from app.modules.academic.domain.types import (
    AcademicYearStatus,
    SemesterStatus,
)


@dataclass
class AcademicYear:
    id: str
    code: str
    start_year: int
    end_year: int
    start_date: date
    end_date: date
    status: AcademicYearStatus

    def validate(self) -> Result[AcademicYear, CalendarRuleViolation]:
        if (
            self.start_year >= self.end_year
            or not 1000 <= self.start_year <= 9999
            or not 1000 <= self.end_year <= 9999
            or self.code != f"{self.start_year:04d}-{self.end_year:04d}"
        ):
            return Failure(
                CalendarRuleViolation(
                    "Academic year code must match its start and end years"
                )
            )
        if self.start_date >= self.end_date:
            return Failure(
                CalendarRuleViolation("Academic year start_date must precede end_date")
            )
        return Success(self)

    def revise(
        self,
        *,
        semesters: Sequence[Semester],
        code: str | None = None,
        start_year: int | None = None,
        end_year: int | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        status: AcademicYearStatus | None = None,
    ) -> Result[AcademicYear, CalendarRuleViolation]:
        updated = replace(
            self,
            code=self.code if code is None else code,
            start_year=self.start_year if start_year is None else start_year,
            end_year=self.end_year if end_year is None else end_year,
            start_date=self.start_date if start_date is None else start_date,
            end_date=self.end_date if end_date is None else end_date,
            status=self.status if status is None else status,
        )
        checked = updated.validate()
        if not is_successful(checked):
            return checked
        order = list(AcademicYearStatus)
        if order.index(updated.status) not in (
            order.index(self.status),
            order.index(self.status) + 1,
        ):
            return Failure(
                CalendarRuleViolation("Invalid academic year status transition")
            )
        if any(
            semester.start_date < updated.start_date
            or semester.end_date > updated.end_date
            for semester in semesters
        ):
            return Failure(
                CalendarRuleViolation("Academic year dates exclude existing semesters")
            )
        return Success(updated)

    def plan_semester(
        self,
        *,
        id: str,
        semester_no: int,
        name: str,
        start_date: date,
        end_date: date,
    ) -> Result[Semester, CalendarRuleViolation]:
        if self.status == AcademicYearStatus.CLOSED:
            return Failure(
                CalendarRuleViolation("Cannot create a semester in a closed year")
            )
        semester = Semester(
            id=id,
            academic_year_id=self.id,
            semester_no=semester_no,
            name=name,
            start_date=start_date,
            end_date=end_date,
            status=SemesterStatus.PLANNED,
        )
        return semester.validate().bind(
            lambda valid: valid.ensure_within(self).map(lambda _: valid)
        )

    def ensure_can_delete(
        self, semesters: Sequence[Semester]
    ) -> Result[None, CalendarRuleViolation]:
        if semesters:
            return Failure(
                CalendarRuleViolation("Cannot delete an academic year with semesters")
            )
        return Success(None)
