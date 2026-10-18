from dataclasses import replace

import pytest

from app.modules.academic.domain.entities import CoursePrerequisite
from app.modules.academic.domain.enums import CourseStatus
from tests.factories import COURSE_ID, OTHER_COURSE_ID, make_course
from tests.helpers import expect_err, expect_ok


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"code": "  "}, "code"),
        ({"code": "X" * 21}, "code"),
        ({"name": " "}, "name"),
        ({"name": "X" * 151}, "name"),
        ({"credits": 0}, "positive"),
        ({"credits": 32768}, "positive"),
    ],
)
def test_course_rejects_invalid_fields(changes: dict, message: str) -> None:
    assert message in str(expect_err(replace(make_course(), **changes).validate()))


def test_course_revise_trims_fields_and_updates_timestamp() -> None:
    initial = make_course()

    changed = expect_ok(
        initial.revise(code=" NEW101 ", name=" Updated ", status=CourseStatus.INACTIVE)
    )

    assert (changed.code, changed.name) == ("NEW101", "Updated")
    assert changed.status is CourseStatus.INACTIVE
    assert changed.updated_at > initial.updated_at
    assert initial.code == "MATH101"


def test_course_revise_invalid_credits_returns_error() -> None:
    assert "positive" in str(expect_err(make_course().revise(credits=-2)))


def test_prerequisite_normalizes_grade() -> None:
    prerequisite = CoursePrerequisite(COURSE_ID, OTHER_COURSE_ID, " b ")

    assert expect_ok(prerequisite.validate()).minimum_grade == "B"


@pytest.mark.parametrize(
    ("course_id", "required_id", "grade", "message"),
    [
        (COURSE_ID, COURSE_ID, "A", "cannot require itself"),
        (COURSE_ID, OTHER_COURSE_ID, " ", "A, B, C, D or F"),
        (COURSE_ID, OTHER_COURSE_ID, "ABC", "A, B, C, D or F"),
        (COURSE_ID, OTHER_COURSE_ID, "B+", "A, B, C, D or F"),
    ],
)
def test_prerequisite_rejects_invalid_link(
    course_id: str, required_id: str, grade: str, message: str
) -> None:
    value = CoursePrerequisite(course_id, required_id, grade)
    assert message in str(expect_err(value.validate()))
