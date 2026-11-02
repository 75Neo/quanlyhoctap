"""Simple operations for lecturer."""

from collections.abc import Callable
from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.auth.domain.repositories.profile_repositories import (
    LecturerProfileRepository,
)
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class DeleteLecturerProfile:
    key: tuple[str, ...]


class DeleteLecturerProfileHandler:
    def __init__(
        self,
        repository: LecturerProfileRepository,
        is_referenced: Callable[[str], bool],
    ) -> None:
        self.repository = repository
        self.is_referenced = is_referenced

    def handle(self, command: DeleteLecturerProfile) -> Result[None, ResourceError]:
        entity = self.repository.get_by_user_id(command.key[0])
        if entity is None:
            return Failure(ResourceNotFound("Lecturer"))
        if self.is_referenced(command.key[0]):
            return Failure(
                ResourceConflict(
                    "Lecturer is referenced by teaching or grading records"
                )
            )
        return self._write(lambda: self.repository.remove(entity))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(ResourceConflict("Lecturer conflicts with existing data"))
