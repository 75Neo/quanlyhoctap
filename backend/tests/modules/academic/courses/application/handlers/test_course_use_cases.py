from unittest.mock import Mock

import pytest

from app.modules.academic.application.commands.courses.add_course_prerequisite import (
    AddCoursePrerequisite,
    AddCoursePrerequisiteHandler,
)
from app.modules.academic.application.commands.courses.create_course import (
    CreateCourse,
    CreateCourseHandler,
)
from app.modules.academic.application.commands.courses.delete_course import (
    DeleteCourse,
    DeleteCourseHandler,
)
from app.modules.academic.application.commands.courses.remove_course_prerequisite import (
    RemoveCoursePrerequisite,
    RemoveCoursePrerequisiteHandler,
)
from app.modules.academic.application.commands.courses.update_course import (
    UpdateCourse,
    UpdateCourseHandler,
)
from app.modules.academic.application.commands.courses.update_course_prerequisite import (
    UpdateCoursePrerequisite,
    UpdateCoursePrerequisiteHandler,
)
from app.modules.academic.application.errors import CourseConflict, CourseNotFound
from app.modules.academic.domain.entities import CoursePrerequisite
from app.modules.academic.domain.repositories import (
    CourseRepository,
    CourseStorageConflict,
    CourseUsageReader,
)
from app.modules.academic.domain.types import CourseStatus
from tests.factories import COURSE_ID, OTHER_COURSE_ID, make_course
from tests.helpers import expect_conflict, expect_err, expect_ok


@pytest.fixture
def courses() -> Mock:
    repo = Mock(spec=CourseRepository)
    repo.get_by_id.return_value = make_course()
    repo.get_by_code.return_value = None
    repo.get_prerequisite.return_value = None
    repo.list_prerequisites.return_value = []
    repo.add.side_effect = lambda value: value
    repo.update.side_effect = lambda value: value
    repo.add_prerequisite.side_effect = lambda value: value
    repo.update_prerequisite.side_effect = lambda value: value
    return repo


@pytest.fixture
def usage() -> Mock:
    reader = Mock(spec=CourseUsageReader)
    reader.uses_course.return_value = False
    return reader


def _update_course(courses: Mock, usage: Mock) -> UpdateCourseHandler:
    return UpdateCourseHandler(courses, usage, is_referenced=lambda _id: False)


def _delete_course(courses: Mock, usage: Mock) -> DeleteCourseHandler:
    return DeleteCourseHandler(courses, usage, is_referenced=lambda _id: False)


def test_create_course_saves_valid_data(courses: Mock) -> None:
    created = expect_ok(
        CreateCourseHandler(courses).handle(CreateCourse(" MATH101 ", " Calculus ", 3))
    )
    assert created.code == "MATH101" and created.name == "Calculus"
    courses.add.assert_called_once_with(created)


@pytest.mark.parametrize(
    "course_request",
    [
        CreateCourse("  ", "Calculus", 3),
        CreateCourse("MATH101", "Calculus", 0),
    ],
)
def test_create_course_rejects_invalid_data(
    courses: Mock, course_request: CreateCourse
) -> None:
    assert isinstance(
        expect_err(CreateCourseHandler(courses).handle(course_request)), CourseConflict
    )
    courses.add.assert_not_called()


def test_create_course_rejects_duplicate_code(courses: Mock) -> None:
    courses.get_by_code.return_value = make_course()
    assert expect_err(
        CreateCourseHandler(courses).handle(CreateCourse("MATH101", "Calculus", 3))
    ) == CourseConflict("Course code already exists")
    courses.add.assert_not_called()


def test_create_course_maps_storage_conflict(courses: Mock) -> None:
    courses.add.side_effect = CourseStorageConflict()
    assert (
        "conflicts"
        in expect_conflict(
            CreateCourseHandler(courses).handle(CreateCourse("MATH101", "Calculus", 3))
        ).message
    )


def test_update_course_requires_existing_course(courses: Mock, usage: Mock) -> None:
    courses.get_by_id.return_value = None
    assert (
        expect_err(
            _update_course(courses, usage).handle(
                UpdateCourse(id=COURSE_ID, name="New")
            )
        )
        == CourseNotFound()
    )


def test_update_course_rejects_invalid_credits(courses: Mock, usage: Mock) -> None:
    error = expect_conflict(
        _update_course(courses, usage).handle(UpdateCourse(id=COURSE_ID, credits=-1))
    )
    assert "positive" in error.message
    courses.update.assert_not_called()


@pytest.mark.parametrize(
    "course_request",
    [
        UpdateCourse(id=COURSE_ID, credits=4),
        UpdateCourse(id=COURSE_ID, status=CourseStatus.INACTIVE),
    ],
)
def test_update_course_blocks_credit_or_status_changes_when_used(
    courses: Mock, usage: Mock, course_request: UpdateCourse
) -> None:
    usage.uses_course.return_value = True
    error = expect_conflict(_update_course(courses, usage).handle(course_request))
    assert "referenced by curricula" in error.message
    courses.update.assert_not_called()


def test_update_course_allows_name_change_when_used(courses: Mock, usage: Mock) -> None:
    usage.uses_course.return_value = True
    updated = expect_ok(
        _update_course(courses, usage).handle(
            UpdateCourse(id=COURSE_ID, name="Calculus II")
        )
    )
    assert updated.name == "Calculus II"
    courses.update.assert_called_once_with(updated)


def test_update_course_rejects_duplicate_new_code(courses: Mock, usage: Mock) -> None:
    courses.get_by_code.return_value = make_course()
    error = expect_err(
        _update_course(courses, usage).handle(
            UpdateCourse(id=COURSE_ID, code="OTHER101")
        )
    )
    assert error == CourseConflict("Course code already exists")
    courses.update.assert_not_called()


def test_add_prerequisite_requires_both_courses(courses: Mock) -> None:
    courses.get_by_id.return_value = None
    assert (
        expect_err(
            AddCoursePrerequisiteHandler(courses).handle(
                AddCoursePrerequisite(COURSE_ID, OTHER_COURSE_ID, "C")
            )
        )
        == CourseNotFound()
    )


def test_add_prerequisite_rejects_invalid_grade(courses: Mock) -> None:
    assert (
        "grade"
        in expect_conflict(
            AddCoursePrerequisiteHandler(courses).handle(
                AddCoursePrerequisite(COURSE_ID, OTHER_COURSE_ID, "ABC")
            )
        ).message
    )
    courses.add_prerequisite.assert_not_called()


def test_add_prerequisite_rejects_self_reference(courses: Mock) -> None:
    assert (
        "cannot require itself"
        in expect_conflict(
            AddCoursePrerequisiteHandler(courses).handle(
                AddCoursePrerequisite(COURSE_ID, COURSE_ID, "B")
            )
        ).message
    )
    courses.add_prerequisite.assert_not_called()


def test_add_prerequisite_rejects_duplicate(courses: Mock) -> None:
    courses.get_prerequisite.return_value = CoursePrerequisite(
        COURSE_ID, OTHER_COURSE_ID, "B"
    )
    assert (
        "already exists"
        in expect_conflict(
            AddCoursePrerequisiteHandler(courses).handle(
                AddCoursePrerequisite(COURSE_ID, OTHER_COURSE_ID, "B")
            )
        ).message
    )


def test_add_prerequisite_rejects_transitive_cycle(courses: Mock) -> None:
    intermediate_id = "66666666-6666-4666-8666-666666666666"
    courses.list_prerequisites.side_effect = lambda id: {
        OTHER_COURSE_ID: [CoursePrerequisite(OTHER_COURSE_ID, intermediate_id, "C")],
        intermediate_id: [CoursePrerequisite(intermediate_id, COURSE_ID, "D")],
    }.get(id, [])

    error = expect_conflict(
        AddCoursePrerequisiteHandler(courses).handle(
            AddCoursePrerequisite(COURSE_ID, OTHER_COURSE_ID, "B")
        )
    )

    assert "cycle" in error.message
    courses.add_prerequisite.assert_not_called()


def test_add_prerequisite_saves_normalized_grade(courses: Mock) -> None:
    added = expect_ok(
        AddCoursePrerequisiteHandler(courses).handle(
            AddCoursePrerequisite(COURSE_ID, OTHER_COURSE_ID, " b ")
        )
    )
    assert added.minimum_grade == "B"
    courses.add_prerequisite.assert_called_once_with(added)


def test_add_prerequisite_maps_storage_conflict(courses: Mock) -> None:
    courses.add_prerequisite.side_effect = CourseStorageConflict()
    assert (
        "conflicts"
        in expect_conflict(
            AddCoursePrerequisiteHandler(courses).handle(
                AddCoursePrerequisite(COURSE_ID, OTHER_COURSE_ID, "B")
            )
        ).message
    )


def test_update_prerequisite_invalid_grade_does_not_write(courses: Mock) -> None:
    courses.get_prerequisite.return_value = CoursePrerequisite(
        COURSE_ID, OTHER_COURSE_ID, "B"
    )
    assert (
        "grade"
        in expect_conflict(
            UpdateCoursePrerequisiteHandler(courses).handle(
                UpdateCoursePrerequisite(COURSE_ID, OTHER_COURSE_ID, "ABC")
            )
        ).message
    )
    courses.update_prerequisite.assert_not_called()


def test_update_prerequisite_valid_grade(courses: Mock) -> None:
    courses.get_prerequisite.return_value = CoursePrerequisite(
        COURSE_ID, OTHER_COURSE_ID, "B"
    )
    updated = expect_ok(
        UpdateCoursePrerequisiteHandler(courses).handle(
            UpdateCoursePrerequisite(COURSE_ID, OTHER_COURSE_ID, " a ")
        )
    )
    assert updated.minimum_grade == "A"


def test_remove_prerequisite_missing(courses: Mock) -> None:
    assert expect_err(
        RemoveCoursePrerequisiteHandler(courses).handle(
            RemoveCoursePrerequisite(COURSE_ID, OTHER_COURSE_ID)
        )
    ) == CourseNotFound("Course prerequisite")


def test_remove_prerequisite_existing(courses: Mock) -> None:
    link = CoursePrerequisite(COURSE_ID, OTHER_COURSE_ID, "B")
    courses.get_prerequisite.return_value = link
    assert (
        expect_ok(
            RemoveCoursePrerequisiteHandler(courses).handle(
                RemoveCoursePrerequisite(COURSE_ID, OTHER_COURSE_ID)
            )
        )
        is None
    )
    courses.remove_prerequisite.assert_called_once_with(link)


def test_delete_course_blocks_curriculum_usage(courses: Mock, usage: Mock) -> None:
    usage.uses_course.return_value = True
    assert (
        "curricula"
        in expect_conflict(
            _delete_course(courses, usage).handle(DeleteCourse(COURSE_ID))
        ).message
    )
    courses.remove.assert_not_called()


def test_delete_course_maps_storage_conflict(courses: Mock, usage: Mock) -> None:
    courses.remove.side_effect = CourseStorageConflict()
    assert (
        "referenced"
        in expect_conflict(
            _delete_course(courses, usage).handle(DeleteCourse(COURSE_ID))
        ).message
    )
