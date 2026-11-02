"""Simple operations for teaching assignment."""

from collections.abc import Callable
from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.course_class.domain.repositories.teaching_assignment_repository import (
    TeachingAssignmentRepository,
)
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class DeleteTeachingAssignment:
    key: tuple[str, ...]


class DeleteTeachingAssignmentHandler:
    def __init__(
        self,
        repository: TeachingAssignmentRepository,
        is_referenced: Callable[[str, str], bool],
    ) -> None:
        self.repository = repository
        self.is_referenced = is_referenced

    def handle(self, command: DeleteTeachingAssignment) -> Result[None, ResourceError]:
        entity = self.repository.get_by_course_class_id_and_lecturer_id(
            command.key[0], command.key[1]
        )
        if entity is None:
            return Failure(ResourceNotFound("Teaching Assignment"))
        if self.is_referenced(command.key[0], command.key[1]):
            return Failure(
                ResourceConflict(
                    "Lecturer assignment is referenced by classes or grades"
                )
            )
        return self._write(lambda: self.repository.remove(entity))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(
                ResourceConflict("Teaching Assignment conflicts with existing data")
            )
