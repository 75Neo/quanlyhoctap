from dataclasses import replace
from datetime import date

import pytest
from app.modules.academic_calendar.domain.enums import (
    AcademicYearStatus,
    SemesterStatus,
)
from tests.factories import make_semester, make_year
from tests.helpers import expect_err, expect_ok


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"code": "2026-2028"}, "code must match"),
        ({"start_year": 2027}, "code must match"),
        ({"start_date": date(2027, 9, 1)}, "must precede"),
    ],
)
def test_year_rejects_invalid_dates_or_code(changes: dict, message: str) -> None:
    assert message in str(expect_err(replace(make_year(), **changes).validate()))


def test_year_allows_next_status_and_preserves_original() -> None:
    original = make_year()

    changed = expect_ok(original.revise(semesters=[], status=AcademicYearStatus.ACTIVE))

    assert changed.status is AcademicYearStatus.ACTIVE
    assert original.status is AcademicYearStatus.PLANNED


def test_year_rejects_skipped_status() -> None:
    error = expect_err(
        make_year().revise(semesters=[], status=AcademicYearStatus.CLOSED)
    )

    assert "status transition" in str(error)


def test_year_cannot_shrink_dates_around_existing_semester() -> None:
    error = expect_err(
        make_year().revise(semesters=[make_semester()], start_date=date(2026, 10, 1))
    )

    assert "exclude existing semesters" in str(error)


def test_year_plans_semester_within_dates() -> None:
    created = expect_ok(
        make_year().plan_semester(
            id="new-semester",
            semester_no=2,
            name="Semester 2",
            start_date=date(2027, 2, 1),
            end_date=date(2027, 5, 31),
        )
    )

    assert created.semester_no == 2
    assert created.status is SemesterStatus.PLANNED
    assert created.academic_year_id == make_year().id


@pytest.mark.parametrize(
    ("number", "start", "end", "status", "message"),
    [
        (
            0,
            date(2026, 9, 1),
            date(2027, 1, 31),
            AcademicYearStatus.PLANNED,
            "positive",
        ),
        (1, date(2026, 8, 31), date(2027, 1, 31), AcademicYearStatus.PLANNED, "within"),
        (1, date(2027, 2, 1), date(2027, 1, 31), AcademicYearStatus.PLANNED, "precede"),
        (
            1,
            date(2026, 9, 1),
            date(2027, 1, 31),
            AcademicYearStatus.CLOSED,
            "closed year",
        ),
    ],
)
def test_year_rejects_invalid_semester_plans(
    number: int, start: date, end: date, status: AcademicYearStatus, message: str
) -> None:
    result = make_year(status=status).plan_semester(
        id="new-semester",
        semester_no=number,
        name="Semester",
        start_date=start,
        end_date=end,
    )

    assert message in str(expect_err(result))


def test_year_cannot_be_deleted_with_semesters() -> None:
    assert "with semesters" in str(
        expect_err(make_year().ensure_can_delete([make_semester()]))
    )
    assert expect_ok(make_year().ensure_can_delete([])) is None


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"semester_no": 0}, "positive"),
        ({"name": "  "}, "blank"),
        ({"end_date": date(2026, 8, 1)}, "precede"),
    ],
)
def test_semester_rejects_invalid_fields(changes: dict, message: str) -> None:
    assert message in str(expect_err(replace(make_semester(), **changes).validate()))


def test_semester_revise_validates_year_boundaries_and_transitions() -> None:
    year = make_year()
    semester = make_semester()

    assert "within" in str(expect_err(semester.revise(year, end_date=date(2027, 9, 1))))
    assert "status transition" in str(
        expect_err(semester.revise(year, status=SemesterStatus.CLOSED))
    )
    changed = expect_ok(semester.revise(year, status=SemesterStatus.ACTIVE))
    assert changed.status is SemesterStatus.ACTIVE
    assert semester.status is SemesterStatus.PLANNED
