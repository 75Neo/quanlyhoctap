"""Grade entry must preserve identity, validate scores, and record the actor."""

from datetime import UTC, datetime
from decimal import Decimal
from unittest.mock import Mock
from uuid import UUID

import pytest

from app.modules.grading.application.commands.grades.create_grade import (
    CreateGrade,
    CreateGradeHandler,
)
from app.modules.grading.application.commands.grades.update_grade import (
    UpdateGrade,
    UpdateGradeHandler,
)
from app.modules.grading.domain.entities.grade import Grade
from app.modules.grading.domain.repositories.grade_repository import GradeRepository
from app.shared.errors import (
    ResourceConflict,
    ResourceNotFound,
    StorageConflict,
)
from tests.helpers import expect_err, expect_ok

ENROLLMENT = "11111111-1111-4111-8111-111111111111"
COMPONENT = "22222222-2222-4222-8222-222222222222"
LECTURER = "33333333-3333-4333-8333-333333333333"
NOW = datetime(2026, 10, 1, tzinfo=UTC)


def _grade() -> Grade:
    return Grade(ENROLLMENT, COMPONENT, Decimal("7.5"), LECTURER, NOW)


@pytest.fixture
def grades() -> Mock:
    repository = Mock(spec=GradeRepository)
    repository.get_by_enrollment_id_and_grade_component_id.return_value = _grade()
    repository.add.side_effect = lambda value: value
    repository.update.side_effect = lambda value: value
    return repository


def test_create_grade_stamps_authenticated_lecturer(grades: Mock) -> None:
    validate = Mock(return_value=None)
    created = expect_ok(
        CreateGradeHandler(grades, validate).handle(
            CreateGrade(
                {
                    "enrollment_id": UUID(ENROLLMENT),
                    "grade_component_id": UUID(COMPONENT),
                    "score": Decimal("8.25"),
                    "updated_by": "forged",
                },
                LECTURER,
            )
        )
    )
    assert created.enrollment_id == ENROLLMENT
    assert created.grade_component_id == COMPONENT
    assert created.updated_by == LECTURER
    assert created.updated_at.tzinfo is UTC
    assert validate.call_args.args[0]["updated_by"] == LECTURER
    grades.add.assert_called_once_with(created)


def test_create_grade_rejects_invalid_score_before_write(grades: Mock) -> None:
    validate = Mock(return_value="score must be between 0 and 10")
    error = expect_err(
        CreateGradeHandler(grades, validate).handle(
            CreateGrade(
                {
                    "enrollment_id": ENROLLMENT,
                    "grade_component_id": COMPONENT,
                    "score": Decimal(11),
                },
                LECTURER,
            )
        )
    )
    assert error == ResourceConflict("score must be between 0 and 10")
    grades.add.assert_not_called()


def test_create_grade_maps_conflicting_write(grades: Mock) -> None:
    grades.add.side_effect = StorageConflict()
    error = expect_err(
        CreateGradeHandler(grades).handle(
            CreateGrade(
                {
                    "enrollment_id": ENROLLMENT,
                    "grade_component_id": COMPONENT,
                    "score": Decimal(8),
                },
                LECTURER,
            )
        )
    )
    assert error == ResourceConflict("Grade conflicts with existing data")


def test_update_grade_preserves_composite_key(grades: Mock) -> None:
    validate = Mock(return_value=None)
    changed = expect_ok(
        UpdateGradeHandler(grades, validate).handle(
            UpdateGrade(
                (ENROLLMENT, COMPONENT),
                {
                    "enrollment_id": "forged enrollment",
                    "grade_component_id": "forged component",
                    "score": Decimal("9.5"),
                    "updated_by": "forged actor",
                },
                LECTURER,
            )
        )
    )

    assert changed.enrollment_id == ENROLLMENT
    assert changed.grade_component_id == COMPONENT
    assert changed.updated_by == LECTURER
    assert changed.score == Decimal("9.5")
    assert changed.updated_at > NOW
    assert validate.call_args.args[0]["enrollment_id"] == ENROLLMENT
    grades.update.assert_called_once_with(changed)


def test_update_grade_leaves_score_unchanged_if_not_provided(grades: Mock) -> None:
    changed = expect_ok(
        UpdateGradeHandler(grades).handle(
            UpdateGrade((ENROLLMENT, COMPONENT), {}, LECTURER)
        )
    )
    assert changed.score == _grade().score
    grades.update.assert_called_once_with(changed)


def test_update_grade_missing_entry_returns_not_found(grades: Mock) -> None:
    grades.get_by_enrollment_id_and_grade_component_id.return_value = None
    error = expect_err(
        UpdateGradeHandler(grades).handle(
            UpdateGrade((ENROLLMENT, COMPONENT), {"score": Decimal(9)}, LECTURER)
        )
    )
    assert error == ResourceNotFound("Grade")
    grades.update.assert_not_called()


@pytest.mark.parametrize("failure", ["validation", "storage"])
def test_update_grade_rejects_forbidden_or_conflicting_write(
    grades: Mock, failure: str
) -> None:
    validator = Mock(
        return_value="grades cannot be changed for a finalized class"
        if failure == "validation"
        else None
    )
    if failure == "storage":
        grades.update.side_effect = StorageConflict()
    error = expect_err(
        UpdateGradeHandler(grades, validator).handle(
            UpdateGrade((ENROLLMENT, COMPONENT), {"score": Decimal(9)}, LECTURER)
        )
    )
    assert isinstance(error, ResourceConflict)
    if failure == "validation":
        assert error.message == "grades cannot be changed for a finalized class"
        grades.update.assert_not_called()
