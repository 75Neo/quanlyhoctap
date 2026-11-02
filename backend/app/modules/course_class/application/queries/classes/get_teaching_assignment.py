"""Simple operations for teaching assignment."""

from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.course_class.domain.entities.teaching_assignment import (
    TeachingAssignment,
)
from app.modules.course_class.domain.repositories.teaching_assignment_repository import (
    TeachingAssignmentRepository,
)
from app.shared.errors import (
    ResourceError,
    ResourceNotFound,
)


@dataclass(frozen=True, slots=True)
class GetTeachingAssignment:
    key: tuple[str, ...]


class GetTeachingAssignmentHandler:
    def __init__(self, repository: TeachingAssignmentRepository) -> None:
        self.repository = repository

    def handle(
        self, query: GetTeachingAssignment
    ) -> Result[TeachingAssignment, ResourceError]:
        entity = self.repository.get_by_course_class_id_and_lecturer_id(
            query.key[0], query.key[1]
        )
        return (
            Success(entity)
            if entity is not None
            else Failure(ResourceNotFound("Teaching Assignment"))
        )
