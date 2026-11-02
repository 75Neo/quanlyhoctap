"""Visibility and credit rules shared by the student portal queries."""

from uuid import UUID

from app.modules.student_portal.application.ports import StudentPortalReader

GRADE_POINTS = {"A": 4, "B": 3, "C": 2, "D": 1, "F": 0}


def public_view(row: dict) -> dict:
    # Never expose unfinalized grades, even if old enrollment records contain them.
    return {
        key: value
        for key, value in row.items()
        if key not in ("finalized", "grading_status", "enrollment_id")
        and (row["finalized"] or key not in ("final_score", "letter_grade", "result"))
    } | (
        {}
        if row["finalized"]
        else {"final_score": None, "letter_grade": None, "result": None}
    )


def visible_enrollments(
    reader: StudentPortalReader,
    student_id: str,
    semester_id: UUID | None = None,
    status: str | None = None,
) -> list[dict]:
    rows = reader.enrollments(student_id, semester_id)
    return [
        public_view(row) for row in rows if status is None or row["status"] == status
    ]


def published_results(
    reader: StudentPortalReader, student_id: str, semester_id: UUID | None = None
) -> list[dict]:
    records = reader.enrollments(student_id, semester_id)
    published = [r for r in records if r["finalized"] and r["status"] == "COMPLETED"]
    return [
        {
            **public_view(row),
            "components": reader.grade_components(
                row["enrollment_id"], row["course_class_id"]
            ),
        }
        for row in published
    ]
