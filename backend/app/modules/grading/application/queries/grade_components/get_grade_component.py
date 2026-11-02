"""Simple operations for grade component."""

from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.grading.domain.entities.grade_component import GradeComponent
from app.modules.grading.domain.repositories.grade_component_repository import (
    GradeComponentRepository,
)
from app.shared.errors import (
    ResourceError,
    ResourceNotFound,
)


@dataclass(frozen=True, slots=True)
class GetGradeComponent:
    key: tuple[str, ...]


class GetGradeComponentHandler:
    def __init__(self, repository: GradeComponentRepository) -> None:
        self.repository = repository

    def handle(self, query: GetGradeComponent) -> Result[GradeComponent, ResourceError]:
        entity = self.repository.get_by_id(query.key[0])
        return (
            Success(entity)
            if entity is not None
            else Failure(ResourceNotFound("Grade Component"))
        )
