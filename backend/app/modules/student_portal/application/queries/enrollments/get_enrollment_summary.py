"""Counts of the student's enrollments by status."""

from dataclasses import dataclass

from app.modules.student_portal.application.policies import (
    visible_enrollments,
)
from app.modules.student_portal.application.ports import StudentPortalReader


@dataclass(frozen=True, slots=True)
class GetEnrollmentSummary:
    student_id: str


class GetEnrollmentSummaryHandler:
    def __init__(self, reader: StudentPortalReader) -> None:
        self.reader = reader

    def handle(self, query: GetEnrollmentSummary) -> dict:
        rows = visible_enrollments(self.reader, query.student_id)
        return {
            "total": len(rows),
            "registered": sum(r["status"] == "REGISTERED" for r in rows),
            "completed": sum(r["status"] == "COMPLETED" for r in rows),
            "cancelled": sum(r["status"] == "CANCELLED" for r in rows),
        }
