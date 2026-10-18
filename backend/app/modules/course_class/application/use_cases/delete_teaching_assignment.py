"""Simple operations for teaching assignment."""

from collections.abc import Callable

from app.modules.course_class.domain.repositories.teaching_assignment_repository import (
    TeachingAssignmentRepository,
)
from app.shared.resource_errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)
from app.shared.result import Err, Ok, Result


class DeleteTeachingAssignmentUseCase:
    def __init__(
        self,
        repository: TeachingAssignmentRepository,
        is_referenced: Callable[[str, str], bool],
    ) -> None:
        self.repository = repository
        self.is_referenced = is_referenced

    def execute(self, key: tuple[str, ...]) -> Result[None, ResourceError]:
        entity = self.repository.get_by_course_class_id_and_lecturer_id(key[0], key[1])
        if entity is None:
            return Err(ResourceNotFound("Teaching Assignment"))
        if self.is_referenced(key[0], key[1]):
            return Err(
                ResourceConflict(
                    "Lecturer assignment is referenced by classes or grades"
                )
            )
        return self._write(lambda: self.repository.remove(entity))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Ok(callback())
        except StorageConflict:
            return Err(
                ResourceConflict("Teaching Assignment conflicts with existing data")
            )
