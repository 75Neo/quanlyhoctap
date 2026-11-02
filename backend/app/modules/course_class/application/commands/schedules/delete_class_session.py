"""Simple operations for class session."""

from collections.abc import Callable
from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.course_class.domain.repositories.class_session_repository import (
    ClassSessionRepository,
)
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class DeleteClassSession:
    key: tuple[str, ...]


class DeleteClassSessionHandler:
    def __init__(
        self, repository: ClassSessionRepository, is_referenced: Callable[[str], bool]
    ) -> None:
        self.repository = repository
        self.is_referenced = is_referenced

    def handle(self, command: DeleteClassSession) -> Result[None, ResourceError]:
        entity = self.repository.get_by_id(command.key[0])
        if entity is None:
            return Failure(ResourceNotFound("Class Session"))
        if self.is_referenced(command.key[0]):
            return Failure(ResourceConflict("Class session has attendance records"))
        return self._write(lambda: self.repository.remove(entity))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(
                ResourceConflict("Class Session conflicts with existing data")
            )
