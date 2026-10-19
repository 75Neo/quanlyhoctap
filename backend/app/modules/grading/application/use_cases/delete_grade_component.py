"""Simple operations for grade component."""

from collections.abc import Callable

from app.modules.grading.domain.repositories.grade_component_repository import (
    GradeComponentRepository,
)
from app.modules.grading.domain.types.grading_scale import is_required_component
from app.shared.resource_errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)
from app.shared.result import Err, Ok, Result


class DeleteGradeComponentUseCase:
    def __init__(
        self, repository: GradeComponentRepository, is_referenced: Callable[[str], bool]
    ) -> None:
        self.repository = repository
        self.is_referenced = is_referenced

    def execute(self, key: tuple[str, ...]) -> Result[None, ResourceError]:
        entity = self.repository.get_by_id(key[0])
        if entity is None:
            return Err(ResourceNotFound("Grade Component"))
        if is_required_component(entity.name):
            return Err(ResourceConflict("Attendance and exam components are required"))
        if self.is_referenced(key[0]):
            return Err(
                ResourceConflict("Grade component has scores or finalized grades")
            )
        return self._write(lambda: self.repository.remove(entity))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Ok(callback())
        except StorageConflict:
            return Err(ResourceConflict("Grade Component conflicts with existing data"))
