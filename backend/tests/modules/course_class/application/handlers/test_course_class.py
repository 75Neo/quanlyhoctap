"""Course-class lifecycle and protection of finalized grades."""

from datetime import UTC, datetime
from unittest.mock import Mock
from uuid import UUID

import pytest

from app.modules.course_class.application.commands.classes.create_course_class import (
    CreateCourseClass,
    CreateCourseClassHandler,
)
from app.modules.course_class.application.commands.classes.delete_course_class import (
    DeleteCourseClass,
    DeleteCourseClassHandler,
)
from app.modules.course_class.application.commands.classes.update_course_class import (
    UpdateCourseClass,
    UpdateCourseClassHandler,
)
from app.modules.course_class.application.queries.classes.list_course_classes import (
    ListCourseClasses,
    ListCourseClassesHandler,
)
from app.modules.course_class.domain.entities.course_class import CourseClass
from app.modules.course_class.domain.repositories.course_class_repository import (
    CourseClassRepository,
)
from app.modules.course_class.domain.types import CourseClassStatus, GradingStatus
from app.shared.errors import (
    ResourceConflict,
    ResourceNotFound,
    StorageConflict,
)
from tests.helpers import expect_err, expect_ok

CLASS = "11111111-1111-4111-8111-111111111111"
COURSE = "22222222-2222-4222-8222-222222222222"
SEMESTER = "33333333-3333-4333-8333-333333333333"
LECTURER = "44444444-4444-4444-8444-444444444444"
NOW = datetime(2026, 10, 1, tzinfo=UTC)


def _course_class(*, finalized: bool = False) -> CourseClass:
    return CourseClass(
        CLASS,
        COURSE,
        SEMESTER,
        "CS01",
        40,
        CourseClassStatus.CLOSED,
        GradingStatus.FINALIZED if finalized else GradingStatus.DRAFT,
        LECTURER if finalized else None,
        NOW if finalized else None,
        NOW,
        NOW,
    )


@pytest.fixture
def classes() -> Mock:
    repository = Mock(spec=CourseClassRepository)
    repository.get_by_id.return_value = _course_class()
    repository.add.side_effect = lambda value: value
    repository.update.side_effect = lambda value: value
    repository.remove.return_value = None
    return repository


def test_create_class_sets_draft_grading_and_own_timestamps(classes: Mock) -> None:
    validate = Mock(return_value=None)
    created = expect_ok(
        CreateCourseClassHandler(classes, validate).handle(
            CreateCourseClass(
                {
                    "course_id": UUID(COURSE),
                    "semester_id": UUID(SEMESTER),
                    "class_code": "CS01",
                    "capacity": 40,
                    "status": CourseClassStatus.DRAFT,
                    "grading_status": GradingStatus.FINALIZED,
                    "finalized_by": LECTURER,
                }
            )
        )
    )
    assert str(UUID(created.id)) == created.id
    assert created.course_id == COURSE
    assert created.grading_status is GradingStatus.DRAFT
    assert created.finalized_by is None and created.finalized_at is None
    assert created.created_at == created.updated_at
    assert created.created_at.tzinfo is UTC
    classes.add.assert_called_once_with(created)
    validate.assert_called_once()


def test_create_class_rejects_reference_validation_error(classes: Mock) -> None:
    error = expect_err(
        CreateCourseClassHandler(classes, lambda _: "semester missing").handle(
            CreateCourseClass({"course_id": COURSE, "semester_id": SEMESTER})
        )
    )
    assert error == ResourceConflict("semester missing")
    classes.add.assert_not_called()


def test_create_class_with_schedules_passes_new_class_id_to_repository(
    classes: Mock,
) -> None:
    classes.add_with_schedules.side_effect = lambda entity, schedules: entity
    created = expect_ok(
        CreateCourseClassHandler(classes).handle(
            CreateCourseClass(
                {
                    "course_id": COURSE,
                    "semester_id": SEMESTER,
                    "class_code": "CS02",
                    "capacity": 40,
                    "status": CourseClassStatus.DRAFT,
                    "schedules": [
                        {
                            "room_id": UUID(LECTURER),
                            "day_of_week": 1,
                            "start_period_no": 1,
                            "end_period_no": 2,
                            "start_date": NOW.date(),
                            "end_date": NOW.date(),
                        }
                    ],
                }
            )
        )
    )
    entity, schedules = classes.add_with_schedules.call_args.args
    assert created == entity
    assert len(schedules) == 1
    assert schedules[0].course_class_id == created.id
    assert schedules[0].room_id == LECTURER
    classes.add.assert_not_called()


def test_create_class_maps_schedule_validation_error(classes: Mock) -> None:
    classes.add_with_schedules.side_effect = ValueError("Schedule conflict")
    error = expect_err(
        CreateCourseClassHandler(classes).handle(
            CreateCourseClass(
                {
                    "course_id": COURSE,
                    "semester_id": SEMESTER,
                    "class_code": "CS03",
                    "capacity": 40,
                    "status": CourseClassStatus.DRAFT,
                    "schedules": [
                        {
                            "room_id": LECTURER,
                            "day_of_week": 1,
                            "start_period_no": 1,
                            "end_period_no": 2,
                            "start_date": NOW.date(),
                            "end_date": NOW.date(),
                        }
                    ],
                }
            )
        )
    )
    assert error == ResourceConflict("Schedule conflict")


def test_list_course_classes_applies_the_same_filters_to_items_and_count(
    classes: Mock,
) -> None:
    classes.list_page.return_value = [_course_class()]
    classes.count.return_value = 1
    listed = ListCourseClassesHandler(classes).handle(
        ListCourseClasses(1, 20, COURSE, SEMESTER, "CLOSED", "cs0")
    )
    assert len(listed.items) == 1 and listed.total == 1
    expected = {
        "course_id": COURSE,
        "semester_id": SEMESTER,
        "status": "CLOSED",
        "search": "cs0",
    }
    classes.list_page.assert_called_once_with(1, 20, **expected)
    classes.count.assert_called_once_with(**expected)


def test_update_class_allows_capacity_change_before_finalization(classes: Mock) -> None:
    validate = Mock(return_value=None)
    changed = expect_ok(
        UpdateCourseClassHandler(classes, validate).handle(
            UpdateCourseClass((CLASS,), {"capacity": 60})
        )
    )
    assert changed.capacity == 60
    assert changed.updated_at > NOW
    assert validate.call_args.args[0]["capacity"] == 60
    classes.update.assert_called_once_with(changed)


@pytest.mark.parametrize("field", ["grading_status", "finalized_at", "finalized_by"])
def test_update_class_cannot_modify_finalization_fields(
    classes: Mock, field: str
) -> None:
    error = expect_err(
        UpdateCourseClassHandler(classes).handle(
            UpdateCourseClass((CLASS,), {field: None})
        )
    )
    assert error == ResourceConflict(
        "Grade finalization requires the dedicated workflow"
    )
    classes.update.assert_not_called()


def test_update_finalized_class_is_forbidden(classes: Mock) -> None:
    classes.get_by_id.return_value = _course_class(finalized=True)
    error = expect_err(
        UpdateCourseClassHandler(classes).handle(
            UpdateCourseClass((CLASS,), {"capacity": 60})
        )
    )
    assert error == ResourceConflict("Finalized course classes cannot be modified")
    classes.update.assert_not_called()


@pytest.mark.parametrize("finalized,referenced", [(True, False), (False, True)])
def test_delete_class_rejects_finalized_or_referenced_class(
    classes: Mock, finalized: bool, referenced: bool
) -> None:
    classes.get_by_id.return_value = _course_class(finalized=finalized)
    error = expect_err(
        DeleteCourseClassHandler(classes, lambda _: referenced).handle(
            DeleteCourseClass((CLASS,))
        )
    )
    assert isinstance(error, ResourceConflict)
    classes.remove.assert_not_called()


def test_delete_class_removes_unreferenced_unfinalized_class(classes: Mock) -> None:
    assert (
        expect_ok(
            DeleteCourseClassHandler(classes, lambda _: False).handle(
                DeleteCourseClass((CLASS,))
            )
        )
        is None
    )
    classes.remove.assert_called_once_with(_course_class())


def test_delete_missing_class_is_not_found(classes: Mock) -> None:
    classes.get_by_id.return_value = None
    assert expect_err(
        DeleteCourseClassHandler(classes, lambda _: False).handle(
            DeleteCourseClass((CLASS,))
        )
    ) == ResourceNotFound("Course Class")
    classes.remove.assert_not_called()


def test_delete_class_maps_storage_conflict(classes: Mock) -> None:
    classes.remove.side_effect = StorageConflict()
    error = expect_err(
        DeleteCourseClassHandler(classes, lambda _: False).handle(
            DeleteCourseClass((CLASS,))
        )
    )
    assert isinstance(error, ResourceConflict)
