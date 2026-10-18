from datetime import date
from unittest.mock import Mock

import pytest
from app.modules.academic_calendar.application.dto import (
    CreateAcademicYearRequest,
    CreateSemesterRequest,
    UpdateAcademicYearRequest,
    UpdateSemesterRequest,
)
from app.modules.academic_calendar.application.errors import (
    CalendarConflict,
    CalendarNotFound,
)
from app.modules.academic_calendar.application.use_cases import (
    CreateAcademicYearUseCase,
    CreateSemesterUseCase,
    DeleteAcademicYearUseCase,
    DeleteSemesterUseCase,
    UpdateAcademicYearUseCase,
    UpdateSemesterUseCase,
)
from app.modules.academic_calendar.domain.enums import (
    AcademicYearStatus,
    SemesterStatus,
)
from app.modules.academic_calendar.domain.repositories import (
    AcademicYearRepository,
    CalendarStorageConflict,
    SemesterRepository,
)
from tests.factories import SEMESTER_ID, YEAR_ID, make_semester, make_year
from tests.helpers import expect_err, expect_ok


@pytest.fixture
def years() -> Mock:
    repo = Mock(spec=AcademicYearRepository)
    repo.get_by_id.return_value = make_year()
    repo.get_by_code.return_value = None
    repo.add.side_effect = lambda year: year
    repo.update.side_effect = lambda year: year
    repo.remove.side_effect = lambda year: year
    return repo


@pytest.fixture
def semesters() -> Mock:
    repo = Mock(spec=SemesterRepository)
    repo.list_by_academic_year.return_value = []
    repo.get_by_id.return_value = make_semester()
    repo.get_by_academic_year_and_number.return_value = None
    repo.add.side_effect = lambda semester: semester
    repo.update.side_effect = lambda semester: semester
    repo.remove.side_effect = lambda semester: semester
    return repo


def _year_request(**changes: object) -> CreateAcademicYearRequest:
    values = {
        "code": "2026-2027",
        "start_year": 2026,
        "end_year": 2027,
        "start_date": date(2026, 9, 1),
        "end_date": date(2027, 8, 31),
    }
    values.update(changes)
    return CreateAcademicYearRequest(**values)


def _semester_request(**changes: object) -> CreateSemesterRequest:
    values = {
        "academic_year_id": YEAR_ID,
        "semester_no": 1,
        "name": "Semester 1",
        "start_date": date(2026, 9, 1),
        "end_date": date(2027, 1, 31),
    }
    values.update(changes)
    return CreateSemesterRequest(**values)


def test_create_year_saves_valid_data(years: Mock) -> None:
    created = expect_ok(CreateAcademicYearUseCase(years).execute(_year_request()))
    assert (created.code, created.status) == ("2026-2027", AcademicYearStatus.PLANNED)
    years.add.assert_called_once_with(created)


@pytest.mark.parametrize(
    "year_request",
    [
        _year_request(code="bad"),
        _year_request(end_date=date(2026, 8, 1)),
    ],
)
def test_create_year_returns_domain_conflict_without_write(
    years: Mock, year_request: CreateAcademicYearRequest
) -> None:
    assert isinstance(
        expect_err(CreateAcademicYearUseCase(years).execute(year_request)),
        CalendarConflict,
    )
    years.add.assert_not_called()


def test_create_year_rejects_existing_code(years: Mock) -> None:
    years.get_by_code.return_value = make_year()
    assert expect_err(CreateAcademicYearUseCase(years).execute(_year_request())) == (
        CalendarConflict("Academic year code already exists")
    )
    years.add.assert_not_called()


def test_create_year_maps_storage_conflict(years: Mock) -> None:
    years.add.side_effect = CalendarStorageConflict()
    assert isinstance(
        expect_err(CreateAcademicYearUseCase(years).execute(_year_request())),
        CalendarConflict,
    )


def test_update_year_not_found(years: Mock, semesters: Mock) -> None:
    years.get_by_id.return_value = None
    assert expect_err(
        UpdateAcademicYearUseCase(years, semesters).execute(
            UpdateAcademicYearRequest(id=YEAR_ID)
        )
    ) == CalendarNotFound("Academic year")


def test_update_year_rejects_skipped_status_without_write(
    years: Mock, semesters: Mock
) -> None:
    error = expect_err(
        UpdateAcademicYearUseCase(years, semesters).execute(
            UpdateAcademicYearRequest(id=YEAR_ID, status=AcademicYearStatus.CLOSED)
        )
    )
    assert isinstance(error, CalendarConflict)
    assert "transition" in error.message
    years.update.assert_not_called()


def test_update_year_rejects_excluded_semester(years: Mock, semesters: Mock) -> None:
    semesters.list_by_academic_year.return_value = [make_semester()]
    error = expect_err(
        UpdateAcademicYearUseCase(years, semesters).execute(
            UpdateAcademicYearRequest(id=YEAR_ID, start_date=date(2026, 10, 1))
        )
    )
    assert "exclude existing semesters" in error.message
    years.update.assert_not_called()


def test_update_year_allows_next_status(years: Mock, semesters: Mock) -> None:
    updated = expect_ok(
        UpdateAcademicYearUseCase(years, semesters).execute(
            UpdateAcademicYearRequest(id=YEAR_ID, status=AcademicYearStatus.ACTIVE)
        )
    )
    assert updated.status is AcademicYearStatus.ACTIVE
    years.update.assert_called_once_with(updated)


def test_create_semester_rejects_missing_year(years: Mock, semesters: Mock) -> None:
    years.get_by_id.return_value = None
    assert expect_err(
        CreateSemesterUseCase(semesters, years).execute(_semester_request())
    ) == CalendarNotFound("Academic year")
    semesters.add.assert_not_called()


def test_create_semester_rejects_outside_dates(years: Mock, semesters: Mock) -> None:
    error = expect_err(
        CreateSemesterUseCase(semesters, years).execute(
            _semester_request(start_date=date(2026, 8, 31))
        )
    )
    assert "within" in error.message
    semesters.add.assert_not_called()


def test_create_semester_rejects_duplicate_number(years: Mock, semesters: Mock) -> None:
    semesters.get_by_academic_year_and_number.return_value = make_semester()
    assert expect_err(
        CreateSemesterUseCase(semesters, years).execute(_semester_request())
    ) == CalendarConflict("Semester number already exists in this year")
    semesters.add.assert_not_called()


def test_create_semester_saves_valid_data(years: Mock, semesters: Mock) -> None:
    created = expect_ok(
        CreateSemesterUseCase(semesters, years).execute(
            _semester_request(semester_no=2)
        )
    )
    assert (created.academic_year_id, created.semester_no) == (YEAR_ID, 2)
    semesters.add.assert_called_once_with(created)


def test_update_semester_requires_year(years: Mock, semesters: Mock) -> None:
    years.get_by_id.return_value = None
    assert expect_err(
        UpdateSemesterUseCase(semesters, years).execute(
            UpdateSemesterRequest(id=SEMESTER_ID)
        )
    ) == CalendarNotFound("Academic year")


def test_update_semester_rejects_invalid_status(years: Mock, semesters: Mock) -> None:
    error = expect_err(
        UpdateSemesterUseCase(semesters, years).execute(
            UpdateSemesterRequest(id=SEMESTER_ID, status=SemesterStatus.CLOSED)
        )
    )
    assert "transition" in error.message
    semesters.update.assert_not_called()


def test_update_semester_checks_number_conflict(years: Mock, semesters: Mock) -> None:
    semesters.get_by_academic_year_and_number.return_value = make_semester()
    error = expect_err(
        UpdateSemesterUseCase(semesters, years).execute(
            UpdateSemesterRequest(id=SEMESTER_ID, semester_no=2)
        )
    )
    assert "already exists" in error.message
    semesters.update.assert_not_called()


def test_update_semester_saves_valid_change(years: Mock, semesters: Mock) -> None:
    revised = expect_ok(
        UpdateSemesterUseCase(semesters, years).execute(
            UpdateSemesterRequest(id=SEMESTER_ID, name="New name")
        )
    )
    assert revised.name == "New name"
    semesters.update.assert_called_once_with(revised)


def test_delete_year_rejects_existing_semesters(years: Mock, semesters: Mock) -> None:
    semesters.list_by_academic_year.return_value = [make_semester()]
    error = expect_err(DeleteAcademicYearUseCase(years, semesters).execute(YEAR_ID))
    assert "with semesters" in error.message
    years.remove.assert_not_called()


def test_delete_year_maps_storage_conflict(years: Mock, semesters: Mock) -> None:
    years.remove.side_effect = CalendarStorageConflict()
    assert (
        "referenced"
        in expect_err(
            DeleteAcademicYearUseCase(years, semesters).execute(YEAR_ID)
        ).message
    )


def test_delete_year_succeeds(years: Mock, semesters: Mock) -> None:
    assert (
        expect_ok(DeleteAcademicYearUseCase(years, semesters).execute(YEAR_ID)) is None
    )
    years.remove.assert_called_once()


def test_delete_semester_maps_storage_conflict(semesters: Mock) -> None:
    semesters.remove.side_effect = CalendarStorageConflict()
    assert (
        "referenced"
        in expect_err(
            DeleteSemesterUseCase(semesters, is_referenced=lambda _id: False).execute(
                SEMESTER_ID
            )
        ).message
    )
