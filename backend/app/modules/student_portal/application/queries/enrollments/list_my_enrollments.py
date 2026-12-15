"""The student's enrollments, hiding grades that are not finalized."""

from dataclasses import dataclass
from uuid import UUID

from app.modules.student_portal.application.policies import (
    visible_enrollments,
)
from app.modules.student_portal.application.ports import StudentPortalReader


@dataclass(frozen=True, slots=True)
class ListMyEnrollments:
    student_id: str
    semester_id: UUID | None = None
    status: str | None = None
    search: str | None = None


class ListMyEnrollmentsHandler:
    def __init__(self, reader: StudentPortalReader) -> None:
        self.reader = reader

    def handle(self, query: ListMyEnrollments) -> list[dict]:
        items = visible_enrollments(
            self.reader, query.student_id, query.semester_id, query.status
        )
        term = (query.search or "").strip().casefold()
        if not term:
            return items
        return [
            item
            for item in items
            if any(
                term in item[field].casefold()
                for field in ("class_code", "course_code", "course_name")
            )
        ]
