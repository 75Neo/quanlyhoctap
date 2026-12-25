from decimal import Decimal
from unittest.mock import Mock

import pytest

from app.modules.student_portal.application.errors import PortalNotFound
from app.modules.student_portal.application.queries.enrollments import (
    GetEnrollmentSummary,
    GetMyEnrollment,
    ListMyEnrollments,
)
from app.modules.student_portal.application.queries.progress import (
    GetLearningProgress,
)
from app.modules.student_portal.application.queries.results import (
    GetAcademicSummary,
    GetMyResult,
    ListMyResults,
)
from app.modules.student_portal.module import student_portal_queries
from tests.helpers import expect_err, expect_ok


class PortalHarness:
    """Calls each student portal query handler over the same mocked reader."""

    def __init__(self, reader: Mock) -> None:
        self.queries = student_portal_queries(reader)

    def enrollments(self, student_id, semester_id=None, status=None):
        return self.queries.enrollments.handle(
            ListMyEnrollments(student_id, semester_id, status)
        )

    def enrollment(self, student_id, enrollment_id):
        return self.queries.enrollment.handle(
            GetMyEnrollment(student_id, enrollment_id)
        )

    def enrollment_summary(self, student_id):
        return self.queries.enrollment_summary.handle(GetEnrollmentSummary(student_id))

    def results(self, student_id, semester_id=None):
        return self.queries.results.handle(ListMyResults(student_id, semester_id))

    def result(self, student_id, course_class_id):
        return self.queries.result.handle(GetMyResult(student_id, course_class_id))

    def academic_summary(self, student_id, semester_id=None):
        return self.queries.academic_summary.handle(
            GetAcademicSummary(student_id, semester_id)
        )

    def progress(self, student_id):
        return expect_ok(self.queries.progress.handle(GetLearningProgress(student_id)))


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
    portal = PortalHarness(reader)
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
    portal = PortalHarness(reader)
    assert [row["id"] for row in portal.results("student")] == ["e1"]
    reader.grade_components.assert_called_once_with("e1", "class-e1")
    assert isinstance(expect_err(portal.result("student", "class-e2")), PortalNotFound)


def test_student_cannot_read_other_enrollment(reader):
    reader.enrollments.return_value = [enrollment("owned", "a")]
    assert isinstance(
        expect_err(PortalHarness(reader).enrollment("student", "other")), PortalNotFound
    )


def test_gpa_is_credit_weighted_and_repeat_credits_count_once(reader):
    reader.enrollments.return_value = [
        enrollment("e1", "a", credits=3, letter="A"),
        enrollment("e2", "b", credits=1, letter="C"),
        enrollment("e3", "a", credits=3, letter="B"),
    ]
    summary = PortalHarness(reader).academic_summary("student")
    assert summary["gpa_4"] == Decimal("3.29")
    assert summary["earned_credits"] == 4


def test_no_published_grades_means_no_gpa(reader):
    reader.enrollments.return_value = [enrollment("e1", "a", finalized=False)]
    assert PortalHarness(reader).academic_summary("student") == {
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
    summary, courses = PortalHarness(reader).progress("student")
    assert summary["earned_credits"] == 9
    assert summary["remaining_credits"] == 3
    assert [row["completed"] for row in courses] == [False, True, False]


def test_enrollment_status_filter_and_summary(reader):
    reader.enrollments.return_value = [
        enrollment("a", "a", status="REGISTERED"),
        enrollment("b", "b"),
        enrollment("c", "c", status="CANCELLED"),
    ]
    portal = PortalHarness(reader)
    assert [r["id"] for r in portal.enrollments("student", status="CANCELLED")] == ["c"]
    assert portal.enrollment_summary("student") == {
        "total": 3,
        "registered": 1,
        "completed": 1,
        "cancelled": 1,
    }
