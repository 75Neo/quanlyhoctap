"""Rows of the grade import template for a class the lecturer teaches."""

from dataclasses import dataclass
from uuid import UUID

from returns.result import Result

from app.modules.grading.application.errors import (
    GradeImportError,
)
from app.modules.grading.application.grade_import_calls import capture_import_failures
from app.modules.grading.application.ports import GradeImportGateway


@dataclass(frozen=True, slots=True)
class GetGradeImportTemplate:
    course_class_id: UUID
    actor_id: str


class GetGradeImportTemplateHandler:
    def __init__(self, gateway: GradeImportGateway) -> None:
        self.gateway = gateway

    def handle(
        self, query: GetGradeImportTemplate
    ) -> Result[list[dict], GradeImportError]:
        return capture_import_failures(
            lambda: self.gateway.template(query.course_class_id, query.actor_id)
        )
