"""Simple operations for grade component."""

from collections.abc import Callable
from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.grading.domain.repositories.grade_component_repository import (
    GradeComponentRepository,
)
from app.modules.grading.domain.types.grading_scale import is_required_component
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class DeleteGradeComponent:
    key: tuple[str, ...]


class DeleteGradeComponentHandler:
    def __init__(
        self, repository: GradeComponentRepository, is_referenced: Callable[[str], bool]
    ) -> None:
        self.repository = repository
        self.is_referenced = is_referenced

    def handle(self, command: DeleteGradeComponent) -> Result[None, ResourceError]:
        entity = self.repository.get_by_id(command.key[0])
        if entity is None:
            return Failure(ResourceNotFound("Grade Component"))
        if is_required_component(entity.name):
            return Failure(
                ResourceConflict("Attendance and exam components are required")
            )
        if self.is_referenced(command.key[0]):
            return Failure(
                ResourceConflict("Grade component has scores or finalized grades")
            )
        return self._write(lambda: self.repository.remove(entity))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(
                ResourceConflict("Grade Component conflicts with existing data")
            )
