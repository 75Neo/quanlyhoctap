"""Published courses, earned credits and GPA on the 4-point scale."""

from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID

from app.modules.student_portal.application.policies import (
    GRADE_POINTS,
    published_results,
)
from app.modules.student_portal.application.ports import StudentPortalReader


@dataclass(frozen=True, slots=True)
class GetAcademicSummary:
    student_id: str
    semester_id: UUID | None = None


class GetAcademicSummaryHandler:
    def __init__(self, reader: StudentPortalReader) -> None:
        self.reader = reader

    def handle(self, query: GetAcademicSummary) -> dict:
        results = published_results(self.reader, query.student_id, query.semester_id)
        # A repeated course contributes at most once to cumulative credits.
        passed = {
            row["course_id"]: row["credits"]
            for row in results
            if row["result"] == "PASS"
        }
        graded = [row for row in results if row["letter_grade"] in GRADE_POINTS]
        denominator = sum(row["credits"] for row in graded)
        points = sum(
            row["credits"] * GRADE_POINTS[row["letter_grade"]] for row in graded
        )
        return {
            "published_courses": len(results),
            "earned_credits": sum(passed.values()),
            "gpa_4": round(Decimal(points) / Decimal(denominator), 2)
            if denominator
            else None,
        }
