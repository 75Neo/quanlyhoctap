"""Validate an uploaded workbook and keep it for a one-time confirmation."""

from dataclasses import dataclass, field
from uuid import UUID

from returns.result import Result

from app.modules.grading.application.errors import (
    GradeImportError,
)
from app.modules.grading.application.grade_import_calls import capture_import_failures
from app.modules.grading.application.ports import GradeImportGateway


@dataclass(frozen=True, slots=True)
class PreviewGradeImport:
    course_class_id: UUID
    actor_id: str
    contents: bytes = field(repr=False)


class PreviewGradeImportHandler:
    def __init__(self, gateway: GradeImportGateway) -> None:
        self.gateway = gateway

    def handle(self, command: PreviewGradeImport) -> Result[dict, GradeImportError]:
        return capture_import_failures(
            lambda: self.gateway.preview(
                command.course_class_id, command.actor_id, command.contents
            )
        )
