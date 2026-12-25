"""Query use cases delegate filters and return missing records as Results."""

from unittest.mock import Mock

import pytest

from app.modules.academic.application.errors import CalendarNotFound
from app.modules.academic.application.queries.calendar.get_academic_year import (
    GetAcademicYear,
    GetAcademicYearHandler,
)
from app.modules.academic.application.queries.calendar.get_semester import (
    GetSemester,
    GetSemesterHandler,
)
from app.modules.academic.application.queries.calendar.list_academic_years import (
    ListAcademicYears,
    ListAcademicYearsHandler,
)
from app.modules.academic.application.queries.calendar.list_semesters import (
    ListSemesters,
    ListSemestersHandler,
)
from app.modules.academic.domain.repositories import (
    AcademicYearRepository,
    SemesterRepository,
)
from app.modules.academic.domain.types import (
    AcademicYearStatus,
    SemesterStatus,
)
from app.shared.pagination import Page
from tests.factories import SEMESTER_ID, YEAR_ID, make_semester, make_year
from tests.helpers import expect_err, expect_ok


@pytest.mark.parametrize("exists", [False, True])
def test_get_year_returns_result(exists: bool) -> None:
    repo = Mock(spec=AcademicYearRepository)
    expected = make_year() if exists else None
    repo.get_by_id.return_value = expected

    result = GetAcademicYearHandler(repo).handle(GetAcademicYear(YEAR_ID))

    if exists:
        assert expect_ok(result) == expected
    else:
        assert expect_err(result) == CalendarNotFound("Academic year")
    repo.get_by_id.assert_called_once_with(YEAR_ID)


@pytest.mark.parametrize("exists", [False, True])
def test_get_semester_returns_result(exists: bool) -> None:
    repo = Mock(spec=SemesterRepository)
    expected = make_semester() if exists else None
    repo.get_by_id.return_value = expected

    result = GetSemesterHandler(repo).handle(GetSemester(SEMESTER_ID))

    if exists:
        assert expect_ok(result) == expected
    else:
        assert expect_err(result) == CalendarNotFound("Semester")
    repo.get_by_id.assert_called_once_with(SEMESTER_ID)


@pytest.mark.parametrize("status", [None, AcademicYearStatus.ACTIVE])
def test_list_years_passes_status_to_pagination(
    status: AcademicYearStatus | None,
) -> None:
    repo = Mock(spec=AcademicYearRepository)
    repo.list_page.return_value = [make_year()]
    repo.count.return_value = 9

    assert ListAcademicYearsHandler(repo).handle(
        ListAcademicYears(2, 10, status)
    ) == Page(items=[make_year()], total=9)
    repo.list_page.assert_called_once_with(2, 10, status.value if status else None)
    repo.count.assert_called_once_with(status.value if status else None)


@pytest.mark.parametrize("year", [None, YEAR_ID])
@pytest.mark.parametrize("status", [None, SemesterStatus.ACTIVE])
def test_list_semesters_passes_all_filters(
    year: str | None, status: SemesterStatus | None
) -> None:
    repo = Mock(spec=SemesterRepository)
    repo.list_page.return_value = [make_semester()]
    repo.count.return_value = 3

    assert ListSemestersHandler(repo).handle(ListSemesters(3, 5, year, status)) == Page(
        items=[make_semester()], total=3
    )
    repo.list_page.assert_called_once_with(3, 5, year, status.value if status else None)
    repo.count.assert_called_once_with(year, status.value if status else None)
