"""Students enrolled in a course class, for staff or its lecturers."""

from dataclasses import dataclass
from uuid import UUID

from returns.result import Failure, Result, Success

from app.modules.student_portal.application.errors import (
    PortalError,
    PortalForbidden,
    PortalNotFound,
)
from app.modules.student_portal.application.ports import StudentPortalReader


@dataclass(frozen=True, slots=True)
class GetClassRoster:
    course_class_id: UUID
    actor_id: str
    privileged: bool


class GetClassRosterHandler:
    def __init__(self, reader: StudentPortalReader) -> None:
        self.reader = reader

    def handle(self, query: GetClassRoster) -> Result[list[dict], PortalError]:
        try:
            return Success(
                self.reader.roster(
                    query.course_class_id, query.actor_id, query.privileged
                )
            )
        except LookupError as error:
            return Failure(PortalNotFound(str(error)))
        except PermissionError as error:
            return Failure(PortalForbidden(str(error)))
