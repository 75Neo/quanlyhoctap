"""One of the student's enrollments."""

from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.student_portal.application.errors import (
    PortalError,
    PortalNotFound,
)
from app.modules.student_portal.application.policies import (
    visible_enrollments,
)
from app.modules.student_portal.application.ports import StudentPortalReader


@dataclass(frozen=True, slots=True)
class GetMyEnrollment:
    student_id: str
    enrollment_id: str


class GetMyEnrollmentHandler:
    def __init__(self, reader: StudentPortalReader) -> None:
        self.reader = reader

    def handle(self, query: GetMyEnrollment) -> Result[dict, PortalError]:
        item = next(
            (
                row
                for row in visible_enrollments(self.reader, query.student_id)
                if row["id"] == query.enrollment_id
            ),
            None,
        )
        if item is None:
            return Failure(PortalNotFound("Enrollment not found"))
        return Success(item)
