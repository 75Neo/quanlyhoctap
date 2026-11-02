"""The student's finalized result in one course class."""

from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.student_portal.application.errors import (
    PortalError,
    PortalNotFound,
)
from app.modules.student_portal.application.policies import (
    published_results,
)
from app.modules.student_portal.application.ports import StudentPortalReader


@dataclass(frozen=True, slots=True)
class GetMyResult:
    student_id: str
    course_class_id: str


class GetMyResultHandler:
    def __init__(self, reader: StudentPortalReader) -> None:
        self.reader = reader

    def handle(self, query: GetMyResult) -> Result[dict, PortalError]:
        item = next(
            (
                row
                for row in published_results(self.reader, query.student_id)
                if row["course_class_id"] == query.course_class_id
            ),
            None,
        )
        if item is None:
            return Failure(PortalNotFound("Published result not found"))
        return Success(item)
