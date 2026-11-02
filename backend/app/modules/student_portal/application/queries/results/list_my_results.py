"""The student's finalized results with grade components."""

from dataclasses import dataclass
from uuid import UUID

from app.modules.student_portal.application.policies import (
    published_results,
)
from app.modules.student_portal.application.ports import StudentPortalReader


@dataclass(frozen=True, slots=True)
class ListMyResults:
    student_id: str
    semester_id: UUID | None = None


class ListMyResultsHandler:
    def __init__(self, reader: StudentPortalReader) -> None:
        self.reader = reader

    def handle(self, query: ListMyResults) -> list[dict]:
        return published_results(self.reader, query.student_id, query.semester_id)
