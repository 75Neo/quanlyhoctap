from dataclasses import replace

import pytest
from app.modules.curriculum.domain.enums import CurriculumStatus
from tests.factories import make_curriculum, make_link
from tests.helpers import expect_err, expect_ok


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"code": " "}, "code"),
        ({"name": "X" * 151}, "name"),
        ({"version_no": 0}, "version"),
        ({"total_credits": -1}, "credits"),
        ({"total_credits": 32768}, "credits"),
    ],
)
def test_curriculum_rejects_invalid_fields(changes: dict, message: str) -> None:
    assert message in str(expect_err(replace(make_curriculum(), **changes).validate()))


def test_draft_revision_increments_version_and_preserves_old_value() -> None:
    old = make_curriculum()

    new = expect_ok(old.revise(name=" New curriculum ", total_credits=6))

    assert new.name == "New curriculum"
    assert (new.version_no, new.total_credits) == (2, 6)
    assert old.version_no == 1 and old.total_credits == 0


def test_active_curriculum_rejects_content_changes() -> None:
    active = make_curriculum(status=CurriculumStatus.ACTIVE, total_credits=3)
    assert "draft" in str(expect_err(active.revise(name="Changed")))
    assert "draft" in str(expect_err(active.revise(courses_changed=True)))


def test_curriculum_requires_credits_to_activate() -> None:
    assert "empty" in str(
        expect_err(make_curriculum().revise(status=CurriculumStatus.ACTIVE))
    )
    active = expect_ok(
        make_curriculum().revise(status=CurriculumStatus.ACTIVE, total_credits=3)
    )
    assert active.status is CurriculumStatus.ACTIVE
    assert active.total_credits == 3


def test_curriculum_enforces_one_way_status_transitions() -> None:
    assert "status transition" in str(
        expect_err(make_curriculum().revise(status=CurriculumStatus.ARCHIVED))
    )
    active = make_curriculum(status=CurriculumStatus.ACTIVE, total_credits=3)
    assert expect_ok(active.revise(status=CurriculumStatus.ARCHIVED)).status is (
        CurriculumStatus.ARCHIVED
    )
    assert "status transition" in str(
        expect_err(active.revise(status=CurriculumStatus.DRAFT))
    )


def test_curriculum_course_normalizes_group() -> None:
    assert (
        expect_ok(replace(make_link(), course_group="  BASIC ").validate()).course_group
        == "BASIC"
    )


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"recommended_semester": 0}, "positive"),
        ({"recommended_semester": 32768}, "positive"),
        ({"course_group": "X" * 51}, "50"),
    ],
)
def test_curriculum_course_rejects_invalid_link(changes: dict, message: str) -> None:
    assert message in str(expect_err(replace(make_link(), **changes).validate()))
