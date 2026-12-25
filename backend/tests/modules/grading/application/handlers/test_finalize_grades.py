"""Grade finalization must be complete, authorized, and atomic."""

from dataclasses import replace
from datetime import UTC, datetime
from decimal import Decimal
from unittest.mock import Mock

import pytest

from app.modules.course_class.domain.entities.course_class import CourseClass
from app.modules.course_class.domain.types import CourseClassStatus, GradingStatus
from app.modules.enrollment.domain.entities.enrollment import Enrollment
from app.modules.enrollment.domain.types import CourseResult, EnrollmentStatus
from app.modules.grading.application.commands.grades.finalize_grades import (
    FinalizeGrades,
    FinalizeGradesHandler,
    GradeFinalizationGateway,
)
from app.modules.grading.domain.entities.grade import Grade
from app.modules.grading.domain.entities.grade_component import GradeComponent
from app.modules.grading.domain.types.grading_scale import (
    ATTENDANCE_COMPONENT,
    EXAM_COMPONENT,
)
from app.shared.errors import (
    ResourceConflict,
    ResourceNotFound,
    StorageConflict,
)
from tests.helpers import expect_err, expect_ok

CLASS = "11111111-1111-4111-8111-111111111111"
LECTURER = "22222222-2222-4222-8222-222222222222"
PASSING = "33333333-3333-4333-8333-333333333333"
FAILING = "44444444-4444-4444-8444-444444444444"
NOW = datetime(2026, 10, 1, tzinfo=UTC)


def _course_class(
    *,
    status: CourseClassStatus = CourseClassStatus.CLOSED,
    grading_status: GradingStatus = GradingStatus.DRAFT,
) -> CourseClass:
    return CourseClass(
        CLASS,
        "55555555-5555-4555-8555-555555555555",
        "66666666-6666-4666-8666-666666666666",
        "CS01",
        40,
        status,
        grading_status,
        None,
        None,
        NOW,
        NOW,
    )


def _enrollment(enrollment_id: str) -> Enrollment:
    return Enrollment(
        enrollment_id,
        "77777777-7777-4777-8777-777777777777",
        CLASS,
        "88888888-8888-4888-8888-888888888888",
        EnrollmentStatus.REGISTERED,
        NOW,
        None,
        None,
        None,
        None,
    )


def _components() -> list[GradeComponent]:
    return [
        GradeComponent(
            "attendance", CLASS, ATTENDANCE_COMPONENT, Decimal(10), Decimal(10), 1
        ),
        GradeComponent("test", CLASS, "Midterm", Decimal(30), Decimal(10), 2),
        GradeComponent("exam", CLASS, EXAM_COMPONENT, Decimal(60), Decimal(10), 3),
    ]


def _grades() -> list[Grade]:
    scores = {
        PASSING: ("9", "8", "7"),
        FAILING: ("0", "2", "4"),
    }
    return [
        Grade(enrollment_id, component_id, Decimal(score), LECTURER, NOW)
        for enrollment_id, values in scores.items()
        for component_id, score in zip(
            ("attendance", "test", "exam"), values, strict=True
        )
    ]


@pytest.fixture
def gateway() -> Mock:
    storage = Mock(spec=GradeFinalizationGateway)
    storage.get_class.return_value = _course_class()
    storage.lecturer_is_assigned.return_value = True
    storage.components_for_class.return_value = _components()
    storage.enrollments_for_class.return_value = [
        _enrollment(PASSING),
        _enrollment(FAILING),
    ]
    storage.grades_for_class.return_value = _grades()
    return storage


def test_finalize_calculates_weighted_results_and_records_actor(gateway: Mock) -> None:
    finalized = expect_ok(
        FinalizeGradesHandler(gateway).handle(FinalizeGrades(CLASS, LECTURER))
    )

    assert finalized.grading_status is GradingStatus.FINALIZED
    assert finalized.finalized_by == LECTURER
    assert finalized.finalized_at is not None
    assert finalized.finalized_at.tzinfo is UTC
    gateway.save_finalization.assert_called_once_with(
        finalized,
        {
            PASSING: (Decimal("7.50"), "B", CourseResult.PASS),
            FAILING: (Decimal("3.00"), "F", CourseResult.FAIL),
        },
    )


def test_finalize_missing_class_is_not_found(gateway: Mock) -> None:
    gateway.get_class.return_value = None
    assert expect_err(
        FinalizeGradesHandler(gateway).handle(FinalizeGrades(CLASS, LECTURER))
    ) == (ResourceNotFound("Course Class"))
    gateway.save_finalization.assert_not_called()


@pytest.mark.parametrize(
    ("status", "grading_status", "reason"),
    [
        (CourseClassStatus.CLOSED, GradingStatus.FINALIZED, "already finalized"),
        (CourseClassStatus.CANCELLED, GradingStatus.DRAFT, "cancelled class"),
        (CourseClassStatus.OPEN, GradingStatus.DRAFT, "Close the course class"),
        (CourseClassStatus.DRAFT, GradingStatus.DRAFT, "Close the course class"),
    ],
)
def test_finalize_requires_closed_unfinalized_class(
    gateway: Mock,
    status: CourseClassStatus,
    grading_status: GradingStatus,
    reason: str,
) -> None:
    gateway.get_class.return_value = _course_class(
        status=status, grading_status=grading_status
    )
    error = expect_err(
        FinalizeGradesHandler(gateway).handle(FinalizeGrades(CLASS, LECTURER))
    )
    assert isinstance(error, ResourceConflict) and reason in error.message
    gateway.components_for_class.assert_not_called()
    gateway.save_finalization.assert_not_called()


def test_finalize_rejects_unassigned_lecturer(gateway: Mock) -> None:
    gateway.lecturer_is_assigned.return_value = False
    error = expect_err(
        FinalizeGradesHandler(gateway).handle(FinalizeGrades(CLASS, LECTURER))
    )
    assert error == ResourceConflict("Lecturer is not assigned to this course class")
    gateway.components_for_class.assert_not_called()
    gateway.save_finalization.assert_not_called()


@pytest.mark.parametrize("weights", [(), (10, 30, 50), (0, 0, 0)])
def test_finalize_requires_weights_summing_to_100(
    gateway: Mock, weights: tuple[int, ...]
) -> None:
    gateway.components_for_class.return_value = [
        replace(component, weight=Decimal(weight))
        for component, weight in zip(_components(), weights, strict=False)
    ]
    error = expect_err(
        FinalizeGradesHandler(gateway).handle(FinalizeGrades(CLASS, LECTURER))
    )
    assert error == ResourceConflict("Grade component weights must total 100")
    gateway.save_finalization.assert_not_called()


@pytest.mark.parametrize(
    "invalid", ["attendance", "exam", "no_test", "duplicate_attendance"]
)
def test_finalize_requires_attendance_exam_and_test_components(
    gateway: Mock, invalid: str
) -> None:
    components = _components()
    if invalid == "attendance":
        components[0] = replace(components[0], name="Quiz")
    elif invalid == "exam":
        components[2] = replace(components[2], name="Quiz")
    elif invalid == "no_test":
        components = [
            replace(components[0], weight=Decimal(40)),
            components[2],
        ]
    else:
        components[1] = replace(components[1], name=ATTENDANCE_COMPONENT)
    gateway.components_for_class.return_value = components
    error = expect_err(
        FinalizeGradesHandler(gateway).handle(FinalizeGrades(CLASS, LECTURER))
    )
    assert error == ResourceConflict(
        "Attendance, exam and at least one test are required"
    )
    gateway.save_finalization.assert_not_called()


def test_finalize_requires_ten_point_scale(gateway: Mock) -> None:
    components = _components()
    components[1] = replace(components[1], max_score=Decimal(20))
    gateway.components_for_class.return_value = components
    error = expect_err(
        FinalizeGradesHandler(gateway).handle(FinalizeGrades(CLASS, LECTURER))
    )
    assert error == ResourceConflict("All grades must use the 10-point scale")
    gateway.save_finalization.assert_not_called()


def test_finalize_rejects_empty_class(gateway: Mock) -> None:
    gateway.enrollments_for_class.return_value = []
    error = expect_err(
        FinalizeGradesHandler(gateway).handle(FinalizeGrades(CLASS, LECTURER))
    )
    assert error == ResourceConflict("Class has no active enrollments to finalize")
    gateway.save_finalization.assert_not_called()


def test_finalize_rejects_missing_score_for_any_enrollment(gateway: Mock) -> None:
    gateway.grades_for_class.return_value = _grades()[:-1]
    error = expect_err(
        FinalizeGradesHandler(gateway).handle(FinalizeGrades(CLASS, LECTURER))
    )
    assert error == ResourceConflict("Every enrollment must have all grade components")
    gateway.save_finalization.assert_not_called()


@pytest.mark.parametrize("score", [Decimal("-0.1"), Decimal("10.1")])
def test_finalize_rejects_out_of_range_scores(gateway: Mock, score: Decimal) -> None:
    grades = _grades()
    grades[0] = replace(grades[0], score=score)
    gateway.grades_for_class.return_value = grades
    error = expect_err(
        FinalizeGradesHandler(gateway).handle(FinalizeGrades(CLASS, LECTURER))
    )
    assert error == ResourceConflict("Grade must be between 0 and 10")
    gateway.save_finalization.assert_not_called()


def test_finalize_maps_concurrent_storage_conflict(gateway: Mock) -> None:
    gateway.save_finalization.side_effect = StorageConflict()
    error = expect_err(
        FinalizeGradesHandler(gateway).handle(FinalizeGrades(CLASS, LECTURER))
    )
    assert error == ResourceConflict(
        "Could not finalize grades due to concurrent changes"
    )
    gateway.save_finalization.assert_called_once()
