"""Only the lecturer assigned to a session may mark or change attendance."""

from datetime import UTC, datetime
from unittest.mock import Mock
from uuid import UUID

import pytest

from app.modules.course_class.application.commands.attendance.create_attendance import (
    CreateAttendance,
    CreateAttendanceHandler,
)
from app.modules.course_class.application.commands.attendance.update_attendance import (
    UpdateAttendance,
    UpdateAttendanceHandler,
)
from app.modules.course_class.domain.entities.attendance import Attendance
from app.modules.course_class.domain.repositories.attendance_repository import (
    AttendanceRepository,
)
from app.modules.course_class.domain.types import AttendanceStatus
from app.shared.errors import (
    ResourceConflict,
    ResourceNotFound,
    StorageConflict,
)
from tests.helpers import expect_err, expect_ok

SESSION = "11111111-1111-4111-8111-111111111111"
ENROLLMENT = "22222222-2222-4222-8222-222222222222"
LECTURER = "33333333-3333-4333-8333-333333333333"
NOW = datetime(2026, 10, 1, tzinfo=UTC)


def _attendance() -> Attendance:
    return Attendance(
        SESSION, ENROLLMENT, AttendanceStatus.PRESENT, "", LECTURER, NOW, NOW
    )


@pytest.fixture
def records() -> Mock:
    repository = Mock(spec=AttendanceRepository)
    repository.get_by_class_session_id_and_enrollment_id.return_value = _attendance()
    repository.add.side_effect = lambda value: value
    repository.update.side_effect = lambda value: value
    return repository


def test_mark_attendance_stamps_lecturer_and_time(records: Mock) -> None:
    teaches = Mock(return_value=True)
    validate = Mock(return_value=None)
    entry = expect_ok(
        CreateAttendanceHandler(records, validate, teaches).handle(
            CreateAttendance(
                {
                    "class_session_id": UUID(SESSION),
                    "enrollment_id": UUID(ENROLLMENT),
                    "status": AttendanceStatus.LATE,
                    "note": "Arrived 10 minutes late",
                    "marked_by": "spoofed actor",
                },
                LECTURER,
            )
        )
    )

    assert entry.class_session_id == SESSION
    assert entry.enrollment_id == ENROLLMENT
    assert entry.status is AttendanceStatus.LATE
    assert entry.marked_by == LECTURER
    assert entry.marked_at.tzinfo is UTC
    assert entry.updated_at.tzinfo is UTC
    teaches.assert_called_once_with(SESSION, LECTURER)
    assert validate.call_args.args[0]["marked_by"] == LECTURER
    records.add.assert_called_once_with(entry)


def test_unassigned_lecturer_cannot_create_attendance(records: Mock) -> None:
    validate = Mock()
    error = expect_err(
        CreateAttendanceHandler(records, validate, lambda *_: False).handle(
            CreateAttendance(
                {"class_session_id": SESSION, "enrollment_id": ENROLLMENT}, LECTURER
            )
        )
    )
    assert error == ResourceNotFound("Attendance")
    validate.assert_not_called()
    records.add.assert_not_called()


def test_create_attendance_rejects_ineligible_enrollment(records: Mock) -> None:
    validate = Mock(return_value="enrollment is not in this class")
    error = expect_err(
        CreateAttendanceHandler(records, validate, lambda *_: True).handle(
            CreateAttendance(
                {"class_session_id": SESSION, "enrollment_id": ENROLLMENT}, LECTURER
            )
        )
    )
    assert error == ResourceConflict("enrollment is not in this class")
    records.add.assert_not_called()


def test_create_attendance_maps_duplicate_record_conflict(records: Mock) -> None:
    records.add.side_effect = StorageConflict()
    error = expect_err(
        CreateAttendanceHandler(records, lambda _: None, lambda *_: True).handle(
            CreateAttendance(
                {
                    "class_session_id": SESSION,
                    "enrollment_id": ENROLLMENT,
                    "status": AttendanceStatus.PRESENT,
                    "note": "",
                },
                LECTURER,
            )
        )
    )
    assert error == ResourceConflict("Attendance conflicts with existing data")


def test_update_attendance_rechecks_lecturer_before_lookup(records: Mock) -> None:
    error = expect_err(
        UpdateAttendanceHandler(records, lambda *_: False, Mock()).handle(
            UpdateAttendance(
                (SESSION, ENROLLMENT), {"status": AttendanceStatus.ABSENT}, LECTURER
            )
        )
    )
    assert error == ResourceNotFound("Attendance")
    records.get_by_class_session_id_and_enrollment_id.assert_not_called()
    records.update.assert_not_called()


def test_update_attendance_requires_existing_record(records: Mock) -> None:
    records.get_by_class_session_id_and_enrollment_id.return_value = None
    error = expect_err(
        UpdateAttendanceHandler(records, lambda *_: True, Mock()).handle(
            UpdateAttendance(
                (SESSION, ENROLLMENT), {"status": AttendanceStatus.ABSENT}, LECTURER
            )
        )
    )
    assert error == ResourceNotFound("Attendance")
    records.update.assert_not_called()


def test_update_attendance_changes_status_and_records_actor(records: Mock) -> None:
    validate = Mock(return_value=None)
    changed = expect_ok(
        UpdateAttendanceHandler(records, lambda *_: True, validate).handle(
            UpdateAttendance(
                (SESSION, ENROLLMENT),
                {"status": AttendanceStatus.EXCUSED, "note": "Medical leave"},
                LECTURER,
            )
        )
    )

    assert changed.status is AttendanceStatus.EXCUSED
    assert changed.note == "Medical leave"
    assert changed.marked_by == LECTURER
    assert changed.marked_at == NOW  # original check-in timestamp is preserved
    assert changed.updated_at > NOW
    validate.assert_called_once_with(vars(changed))
    records.update.assert_called_once_with(changed)


@pytest.mark.parametrize("failure", ["validation", "storage"])
def test_update_attendance_rejects_invalid_or_conflicting_write(
    records: Mock, failure: str
) -> None:
    validate = Mock(
        return_value="class session is closed" if failure == "validation" else None
    )
    if failure == "storage":
        records.update.side_effect = StorageConflict()

    error = expect_err(
        UpdateAttendanceHandler(records, lambda *_: True, validate).handle(
            UpdateAttendance(
                (SESSION, ENROLLMENT), {"status": AttendanceStatus.ABSENT}, LECTURER
            )
        )
    )

    assert isinstance(error, ResourceConflict)
    if failure == "validation":
        assert error.message == "class session is closed"
        records.update.assert_not_called()
