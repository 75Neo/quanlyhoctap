"""Simple operations for grade component."""

from app.modules.grading.domain.entities.grade_component import GradeComponent
from app.modules.grading.domain.repositories.grade_component_repository import (
    GradeComponentRepository,
)
from app.shared.resource_errors import (
    ResourceError,
    ResourceNotFound,
)
from app.shared.result import Err, Ok, Result


class GetGradeComponentUseCase:
    def __init__(self, repository: GradeComponentRepository) -> None:
        self.repository = repository

    def execute(self, key: tuple[str, ...]) -> Result[GradeComponent, ResourceError]:
        entity = self.repository.get_by_id(key[0])
        return (
            Ok(entity)
            if entity is not None
            else Err(ResourceNotFound("Grade Component"))
        )
