"""Write a previewed grade import, consuming its confirmation token."""

from dataclasses import dataclass, field
from uuid import UUID

from returns.result import Result

from app.modules.grading.application.errors import (
    GradeImportError,
)
from app.modules.grading.application.grade_import_calls import capture_import_failures
from app.modules.grading.application.ports import GradeImportGateway


@dataclass(frozen=True, slots=True)
class ConfirmGradeImport:
    course_class_id: UUID
    actor_id: str
    confirm_token: str = field(repr=False)


class ConfirmGradeImportHandler:
    def __init__(self, gateway: GradeImportGateway) -> None:
        self.gateway = gateway

    def handle(self, command: ConfirmGradeImport) -> Result[dict, GradeImportError]:
        return capture_import_failures(
            lambda: self.gateway.confirm(
                command.course_class_id, command.actor_id, command.confirm_token
            )
        )
