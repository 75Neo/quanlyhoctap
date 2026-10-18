"""Simple operations for teaching assignment."""

from app.modules.course_class.domain.entities.teaching_assignment import (
    TeachingAssignment,
)
from app.modules.course_class.domain.repositories.teaching_assignment_repository import (
    TeachingAssignmentRepository,
)
from app.shared.resource_errors import (
    ResourceError,
    ResourceNotFound,
)
from app.shared.result import Err, Ok, Result


class GetTeachingAssignmentUseCase:
    def __init__(self, repository: TeachingAssignmentRepository) -> None:
        self.repository = repository

    def execute(
        self, key: tuple[str, ...]
    ) -> Result[TeachingAssignment, ResourceError]:
        entity = self.repository.get_by_course_class_id_and_lecturer_id(key[0], key[1])
        return (
            Ok(entity)
            if entity is not None
            else Err(ResourceNotFound("Teaching Assignment"))
        )
