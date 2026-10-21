"""Student read-model rules, independent of storage and HTTP."""

from decimal import Decimal
from typing import Protocol
from uuid import UUID


class StudentReader(Protocol):
    def enrollments(
        self, student_id: str, semester_id: UUID | None = None
    ) -> list[dict]: ...
    def grade_components(
        self, enrollment_id: str, course_class_id: str
    ) -> list[dict]: ...
    def curriculum(self, student_id: str) -> tuple[dict, list[dict]]: ...


GRADE_POINTS = {"A": 4, "B": 3, "C": 2, "D": 1, "F": 0}


class StudentPortalService:
    def __init__(self, reader: StudentReader):
        self.reader = reader

    def enrollments(
        self,
        student_id: str,
        semester_id: UUID | None = None,
        status: str | None = None,
    ) -> list[dict]:
        rows = self.reader.enrollments(student_id, semester_id)
        return [
            self._public(row)
            for row in rows
            if status is None or row["status"] == status
        ]

    @staticmethod
    def _public(row: dict) -> dict:
        # Never expose unfinalized grades, even if old enrollment records contain them.
        return {
            key: value
            for key, value in row.items()
            if key not in ("finalized", "grading_status", "enrollment_id")
            and (
                row["finalized"] or key not in ("final_score", "letter_grade", "result")
            )
        } | (
            {}
            if row["finalized"]
            else {"final_score": None, "letter_grade": None, "result": None}
        )

    def enrollment(self, student_id: str, enrollment_id: str) -> dict:
        item = next(
            (r for r in self.enrollments(student_id) if r["id"] == enrollment_id), None
        )
        if item is None:
            raise LookupError("Enrollment not found")
        return item

    def results(self, student_id: str, semester_id: UUID | None = None) -> list[dict]:
        records = self.reader.enrollments(student_id, semester_id)
        published = [
            r for r in records if r["finalized"] and r["status"] == "COMPLETED"
        ]
        return [
            {
                **self._public(row),
                "components": self.reader.grade_components(
                    row["enrollment_id"], row["course_class_id"]
                ),
            }
            for row in published
        ]

    def result(self, student_id: str, class_id: str) -> dict:
        item = next(
            (r for r in self.results(student_id) if r["course_class_id"] == class_id),
            None,
        )
        if item is None:
            raise LookupError("Published result not found")
        return item

    def academic_summary(
        self, student_id: str, semester_id: UUID | None = None
    ) -> dict:
        results = self.results(student_id, semester_id)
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

    def progress(self, student_id: str) -> tuple[dict, list[dict]]:
        curriculum, courses = self.reader.curriculum(student_id)
        passed = {
            row["course_id"]
            for row in self.results(student_id)
            if row["result"] == "PASS"
        }
        details = [
            {**course, "completed": course["course_id"] in passed} for course in courses
        ]
        required = sum(c["credits"] for c in details if c["is_required"])
        required_done = sum(
            c["credits"] for c in details if c["is_required"] and c["completed"]
        )
        target = curriculum["total_credits"]
        elective_done = sum(
            c["credits"] for c in details if not c["is_required"] and c["completed"]
        )
        # The existing curriculum stores only a total credit target, without
        # elective-group quotas. Extra electives must not hide missing core courses.
        elective_quota = max(0, target - required)
        earned = min(target, required_done + min(elective_done, elective_quota))
        summary = {
            **curriculum,
            "earned_credits": earned,
            "remaining_credits": max(0, target - earned),
            "completion_percentage": round(100 * earned / target, 2) if target else 0,
            "required_credits": required,
            "required_completed_credits": required_done,
            "elective_completed_credits": min(elective_done, elective_quota),
        }
        return summary, details

    def enrollment_summary(self, student_id: str) -> dict:
        rows = self.enrollments(student_id)
        return {
            "total": len(rows),
            "registered": sum(r["status"] == "REGISTERED" for r in rows),
            "completed": sum(r["status"] == "COMPLETED" for r in rows),
            "cancelled": sum(r["status"] == "CANCELLED" for r in rows),
        }
