"""Registration workflows: enrollment ownership, state, and period transitions."""

from dataclasses import replace
from datetime import UTC, datetime
from decimal import Decimal
from unittest.mock import Mock
from uuid import UUID

import pytest

from app.modules.enrollment.application.commands.enrollments.cancel_course_registration import (
    CancelCourseRegistration,
    CancelCourseRegistrationHandler,
)
from app.modules.enrollment.application.commands.enrollments.create_enrollment import (
    CreateEnrollmentHandler,
)
from app.modules.enrollment.application.commands.enrollments.register_course_class import (
    RegisterCourseClass,
    RegisterCourseClassHandler,
)
from app.modules.enrollment.application.commands.enrollments.update_enrollment import (
    UpdateEnrollment,
    UpdateEnrollmentHandler,
)
from app.modules.enrollment.application.commands.periods.close_registration_period import (
    CloseRegistrationPeriod,
    CloseRegistrationPeriodHandler,
)
from app.modules.enrollment.application.commands.periods.open_registration_period import (
    OpenRegistrationPeriod,
    OpenRegistrationPeriodHandler,
)
from app.modules.enrollment.domain.entities.enrollment import Enrollment
from app.modules.enrollment.domain.entities.registration_period import (
    RegistrationPeriod,
)
from app.modules.enrollment.domain.repositories.enrollment_repository import (
    EnrollmentRepository,
)
from app.modules.enrollment.domain.repositories.registration_period_repository import (
    RegistrationPeriodRepository,
)
from app.modules.enrollment.domain.types import (
    CourseResult,
    EnrollmentStatus,
    RegistrationPeriodStatus,
)
from app.shared.errors import (
    ResourceConflict,
    ResourceNotFound,
    StorageConflict,
)
from tests.helpers import expect_err, expect_ok

STUDENT = "11111111-1111-4111-8111-111111111111"
OTHER_STUDENT = "22222222-2222-4222-8222-222222222222"
CLASS = "33333333-3333-4333-8333-333333333333"
PERIOD = "44444444-4444-4444-8444-444444444444"
ENROLLMENT = "55555555-5555-4555-8555-555555555555"
NOW = datetime(2026, 10, 1, tzinfo=UTC)


def _enrollment(status: EnrollmentStatus = EnrollmentStatus.REGISTERED) -> Enrollment:
    return Enrollment(
        ENROLLMENT,
        STUDENT,
        CLASS,
        PERIOD,
        status,
        NOW,
        NOW if status == EnrollmentStatus.CANCELLED else None,
        None,
        None,
        None,
    )


def _period(
    status: RegistrationPeriodStatus = RegistrationPeriodStatus.SCHEDULED,
    *,
    expired: bool = False,
) -> RegistrationPeriod:
    return RegistrationPeriod(
        PERIOD,
        "66666666-6666-4666-8666-666666666666",
        "Fall registration",
        datetime(2019 if expired else 2026, 9, 1, tzinfo=UTC),
        datetime(2020 if expired else 2099, 11, 1, tzinfo=UTC),
        datetime(2020 if expired else 2099, 10, 1, tzinfo=UTC),
        24,
        status,
    )


@pytest.fixture
def enrollments() -> Mock:
    repository = Mock(spec=EnrollmentRepository)
    repository.get_by_id.return_value = _enrollment()
    repository.get_by_student_and_class.return_value = None
    repository.add.side_effect = lambda entity: entity
    repository.update.side_effect = lambda entity: entity
    return repository


@pytest.fixture
def periods() -> Mock:
    repository = Mock(spec=RegistrationPeriodRepository)
    repository.get_by_id.return_value = _period()
    repository.update.side_effect = lambda entity: entity
    return repository


def test_register_new_student_creates_clean_enrollment(enrollments: Mock) -> None:
    validate = Mock(return_value=None)
    create = CreateEnrollmentHandler(enrollments, validate)

    enrolled = expect_ok(
        RegisterCourseClassHandler(enrollments, create, validate).handle(
            RegisterCourseClass(STUDENT, CLASS, PERIOD)
        )
    )

    assert str(UUID(enrolled.id)) == enrolled.id
    assert enrolled.student_id == STUDENT
    assert enrolled.course_class_id == CLASS
    assert enrolled.status is EnrollmentStatus.REGISTERED
    assert enrolled.cancelled_at is None
    assert enrolled.final_score is None and enrolled.result is None
    assert enrolled.registered_at.tzinfo is UTC
    enrollments.add.assert_called_once_with(enrolled)
    enrollments.update.assert_not_called()


@pytest.mark.parametrize(
    "status", [EnrollmentStatus.REGISTERED, EnrollmentStatus.COMPLETED]
)
def test_register_rejects_existing_active_or_completed_enrollment(
    enrollments: Mock, status: EnrollmentStatus
) -> None:
    enrollments.get_by_student_and_class.return_value = _enrollment(status)
    create = Mock(spec=CreateEnrollmentHandler)

    error = expect_err(
        RegisterCourseClassHandler(enrollments, create, Mock()).handle(
            RegisterCourseClass(STUDENT, CLASS, PERIOD)
        )
    )

    assert error == ResourceConflict("Student already registered for this class")
    create.handle.assert_not_called()
    enrollments.update.assert_not_called()


def test_register_reactivates_cancelled_enrollment(enrollments: Mock) -> None:
    old = _enrollment(EnrollmentStatus.CANCELLED)
    enrollments.get_by_student_and_class.return_value = old
    validate = Mock(return_value=None)
    create = Mock(spec=CreateEnrollmentHandler)

    renewed = expect_ok(
        RegisterCourseClassHandler(enrollments, create, validate).handle(
            RegisterCourseClass(STUDENT, CLASS, PERIOD)
        )
    )

    assert renewed.id == old.id
    assert renewed.status is EnrollmentStatus.REGISTERED
    assert renewed.cancelled_at is None
    assert renewed.registered_at > old.registered_at
    validate.assert_called_once()
    assert validate.call_args.args[0]["status"] is EnrollmentStatus.REGISTERED
    create.handle.assert_not_called()
    enrollments.update.assert_called_once_with(renewed)


@pytest.mark.parametrize("failure", ["validation", "storage"])
def test_register_reactivation_does_not_succeed_on_failure(
    enrollments: Mock, failure: str
) -> None:
    enrollments.get_by_student_and_class.return_value = _enrollment(
        EnrollmentStatus.CANCELLED
    )
    validator = Mock(
        return_value="registration is closed" if failure == "validation" else None
    )
    if failure == "storage":
        enrollments.update.side_effect = StorageConflict()

    error = expect_err(
        RegisterCourseClassHandler(enrollments, Mock(), validator).handle(
            RegisterCourseClass(STUDENT, CLASS, PERIOD)
        )
    )

    assert isinstance(error, ResourceConflict)
    if failure == "validation":
        assert error.message == "registration is closed"
        enrollments.update.assert_not_called()


@pytest.mark.parametrize("student_id", [STUDENT, OTHER_STUDENT])
def test_cancel_hides_missing_or_foreign_enrollment(
    enrollments: Mock, student_id: str
) -> None:
    if student_id == STUDENT:
        enrollments.get_by_id.return_value = None
    validate = Mock()

    assert expect_err(
        CancelCourseRegistrationHandler(enrollments, validate).handle(
            CancelCourseRegistration(ENROLLMENT, student_id)
        )
    ) == ResourceNotFound("Enrollment")
    validate.assert_not_called()
    enrollments.update.assert_not_called()


def test_cancel_marks_enrollment_cancelled(enrollments: Mock) -> None:
    validate = Mock(return_value=None)

    cancelled = expect_ok(
        CancelCourseRegistrationHandler(enrollments, validate).handle(
            CancelCourseRegistration(ENROLLMENT, STUDENT)
        )
    )

    assert cancelled.status is EnrollmentStatus.CANCELLED
    assert cancelled.cancelled_at is not None
    assert cancelled.cancelled_at.tzinfo is UTC
    validate.assert_called_once_with(ENROLLMENT, STUDENT)
    enrollments.update.assert_called_once_with(cancelled)


@pytest.mark.parametrize("failure", ["validation", "storage"])
def test_cancel_rejects_invalid_window_or_concurrent_write(
    enrollments: Mock, failure: str
) -> None:
    validate = Mock(
        return_value="cancellation deadline passed" if failure == "validation" else None
    )
    if failure == "storage":
        enrollments.update.side_effect = StorageConflict()

    error = expect_err(
        CancelCourseRegistrationHandler(enrollments, validate).handle(
            CancelCourseRegistration(ENROLLMENT, STUDENT)
        )
    )

    assert isinstance(error, ResourceConflict)
    if failure == "validation":
        assert error.message == "cancellation deadline passed"
        enrollments.update.assert_not_called()


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("status", EnrollmentStatus.COMPLETED),
        ("final_score", Decimal(9)),
        ("letter_grade", "A"),
        ("result", CourseResult.PASS),
    ],
)
def test_update_enrollment_cannot_change_lifecycle_or_grades(
    enrollments: Mock, field: str, value: object
) -> None:
    error = expect_err(
        UpdateEnrollmentHandler(enrollments).handle(
            UpdateEnrollment((ENROLLMENT,), {field: value})
        )
    )
    assert error == ResourceConflict(
        "Enrollment status and results require dedicated workflows"
    )
    enrollments.update.assert_not_called()


def test_update_enrollment_rejects_non_registered_state(enrollments: Mock) -> None:
    enrollments.get_by_id.return_value = _enrollment(EnrollmentStatus.CANCELLED)
    error = expect_err(
        UpdateEnrollmentHandler(enrollments).handle(
            UpdateEnrollment((ENROLLMENT,), {"registration_period_id": PERIOD})
        )
    )
    assert error == ResourceConflict("Only registered enrollments can be updated")
    enrollments.update.assert_not_called()


def test_update_enrollment_validates_new_period(enrollments: Mock) -> None:
    validate = Mock(return_value=None)
    new_period = UUID("77777777-7777-4777-8777-777777777777")
    updated = expect_ok(
        UpdateEnrollmentHandler(enrollments, validate).handle(
            UpdateEnrollment((ENROLLMENT,), {"registration_period_id": new_period})
        )
    )
    assert updated.registration_period_id == str(new_period)
    assert validate.call_args.args[0]["registration_period_id"] == str(new_period)
    enrollments.update.assert_called_once_with(updated)


def test_open_period_transitions_only_scheduled_period(periods: Mock) -> None:
    validate = Mock(return_value=None)
    opened = expect_ok(
        OpenRegistrationPeriodHandler(periods, validate).handle(
            OpenRegistrationPeriod(PERIOD)
        )
    )
    assert opened.status is RegistrationPeriodStatus.OPEN
    assert validate.call_args.args[0]["status"] is RegistrationPeriodStatus.OPEN
    periods.update.assert_called_once_with(opened)


@pytest.mark.parametrize(
    "status", [RegistrationPeriodStatus.OPEN, RegistrationPeriodStatus.CLOSED]
)
def test_open_period_rejects_non_scheduled_status(
    periods: Mock, status: RegistrationPeriodStatus
) -> None:
    periods.get_by_id.return_value = _period(status)
    assert isinstance(
        expect_err(
            OpenRegistrationPeriodHandler(periods, Mock()).handle(
                OpenRegistrationPeriod(PERIOD)
            )
        ),
        ResourceConflict,
    )
    periods.update.assert_not_called()


def test_open_period_rejects_expired_period(periods: Mock) -> None:
    periods.get_by_id.return_value = _period(expired=True)
    validator = Mock()
    error = expect_err(
        OpenRegistrationPeriodHandler(periods, validator).handle(
            OpenRegistrationPeriod(PERIOD)
        )
    )
    assert error == ResourceConflict("Cannot open an expired registration period")
    validator.assert_not_called()
    periods.update.assert_not_called()


def test_open_period_propagates_validation_failure(periods: Mock) -> None:
    validator = Mock(return_value="period overlaps another")
    error = expect_err(
        OpenRegistrationPeriodHandler(periods, validator).handle(
            OpenRegistrationPeriod(PERIOD)
        )
    )
    assert error == ResourceConflict("period overlaps another")
    periods.update.assert_not_called()


def test_close_period_transitions_only_open_period(periods: Mock) -> None:
    periods.get_by_id.return_value = _period(RegistrationPeriodStatus.OPEN)
    closed = expect_ok(
        CloseRegistrationPeriodHandler(periods).handle(CloseRegistrationPeriod(PERIOD))
    )
    assert closed.status is RegistrationPeriodStatus.CLOSED
    periods.update.assert_called_once_with(closed)


def test_close_period_rejects_scheduled_period(periods: Mock) -> None:
    error = expect_err(
        CloseRegistrationPeriodHandler(periods).handle(CloseRegistrationPeriod(PERIOD))
    )
    assert error == ResourceConflict("Only open registration periods can be closed")
    periods.update.assert_not_called()


def test_close_period_concurrent_write_maps_storage_conflict(periods: Mock) -> None:
    periods.get_by_id.return_value = replace(
        _period(), status=RegistrationPeriodStatus.OPEN
    )
    periods.update.side_effect = StorageConflict()
    assert isinstance(
        expect_err(
            CloseRegistrationPeriodHandler(periods).handle(
                CloseRegistrationPeriod(PERIOD)
            )
        ),
        ResourceConflict,
    )
