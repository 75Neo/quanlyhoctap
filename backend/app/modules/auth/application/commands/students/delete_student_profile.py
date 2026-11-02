"""Simple operations for student."""

from collections.abc import Callable
from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.auth.domain.repositories.profile_repositories import (
    StudentProfileRepository,
)
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class DeleteStudentProfile:
    key: tuple[str, ...]


class DeleteStudentProfileHandler:
    def __init__(
        self, repository: StudentProfileRepository, is_referenced: Callable[[str], bool]
    ) -> None:
        self.repository = repository
        self.is_referenced = is_referenced

    def handle(self, command: DeleteStudentProfile) -> Result[None, ResourceError]:
        entity = self.repository.get_by_user_id(command.key[0])
        if entity is None:
            return Failure(ResourceNotFound("Student"))
        if self.is_referenced(command.key[0]):
            return Failure(ResourceConflict("Student has enrollment records"))
        return self._write(lambda: self.repository.remove(entity))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(ResourceConflict("Student conflicts with existing data"))
