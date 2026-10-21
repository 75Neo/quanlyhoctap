from decimal import Decimal
from unittest.mock import Mock

import pytest

from app.modules.student_portal.application.service import StudentPortalService


def enrollment(
    id: str,
    course: str,
    *,
    status: str = "COMPLETED",
    finalized: bool = True,
    letter: str | None = "A",
    result: str | None = "PASS",
    credits: int = 3,
) -> dict:
    return {
        "id": id,
        "enrollment_id": id,
        "course_id": course,
        "course_class_id": f"class-{id}",
        "credits": credits,
        "status": status,
        "finalized": finalized,
        "grading_status": "FINALIZED" if finalized else "OPEN",
        "final_score": Decimal(9),
        "letter_grade": letter,
        "result": result,
    }


@pytest.fixture
def reader():
    return Mock()


def test_enrollment_does_not_leak_unfinalized_grades(reader):
    reader.enrollments.return_value = [enrollment("e1", "course", finalized=False)]
    portal = StudentPortalService(reader)
    item = portal.enrollments("student")[0]
    assert item["final_score"] is None
    assert item["letter_grade"] is None
    assert item["result"] is None
    assert "grading_status" not in item and "enrollment_id" not in item


def test_results_only_include_completed_finalized_enrollments(reader):
    reader.enrollments.return_value = [
        enrollment("e1", "a"),
        enrollment("e2", "b", finalized=False),
        enrollment("e3", "c", status="REGISTERED"),
    ]
    reader.grade_components.return_value = [{"name": "Final", "score": 9}]
    portal = StudentPortalService(reader)
    assert [row["id"] for row in portal.results("student")] == ["e1"]
    reader.grade_components.assert_called_once_with("e1", "class-e1")
    with pytest.raises(LookupError):
        portal.result("student", "class-e2")


def test_student_cannot_read_other_enrollment(reader):
    reader.enrollments.return_value = [enrollment("owned", "a")]
    with pytest.raises(LookupError):
        StudentPortalService(reader).enrollment("student", "other")


def test_gpa_is_credit_weighted_and_repeat_credits_count_once(reader):
    reader.enrollments.return_value = [
        enrollment("e1", "a", credits=3, letter="A"),
        enrollment("e2", "b", credits=1, letter="C"),
        enrollment("e3", "a", credits=3, letter="B"),
    ]
    summary = StudentPortalService(reader).academic_summary("student")
    assert summary["gpa_4"] == Decimal("3.29")
    assert summary["earned_credits"] == 4


def test_no_published_grades_means_no_gpa(reader):
    reader.enrollments.return_value = [enrollment("e1", "a", finalized=False)]
    assert StudentPortalService(reader).academic_summary("student") == {
        "published_courses": 0,
        "earned_credits": 0,
        "gpa_4": None,
    }


def test_electives_cannot_replace_missing_required_credits(reader):
    reader.enrollments.return_value = [enrollment("e1", "elective", credits=9)]
    reader.curriculum.return_value = (
        {"total_credits": 12},
        [
            {"course_id": "core", "credits": 3, "is_required": True},
            {"course_id": "elective", "credits": 9, "is_required": False},
            {"course_id": "extra", "credits": 6, "is_required": False},
        ],
    )
    summary, courses = StudentPortalService(reader).progress("student")
    assert summary["earned_credits"] == 9
    assert summary["remaining_credits"] == 3
    assert [row["completed"] for row in courses] == [False, True, False]


def test_enrollment_status_filter_and_summary(reader):
    reader.enrollments.return_value = [
        enrollment("a", "a", status="REGISTERED"),
        enrollment("b", "b"),
        enrollment("c", "c", status="CANCELLED"),
    ]
    portal = StudentPortalService(reader)
    assert [r["id"] for r in portal.enrollments("student", status="CANCELLED")] == ["c"]
    assert portal.enrollment_summary("student") == {
        "total": 3,
        "registered": 1,
        "completed": 1,
        "cancelled": 1,
    }
