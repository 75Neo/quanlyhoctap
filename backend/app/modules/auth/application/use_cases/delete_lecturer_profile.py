"""Simple operations for lecturer."""

from collections.abc import Callable

from app.modules.auth.domain.repositories.profile_repositories import (
    LecturerProfileRepository,
)
from app.shared.resource_errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)
from app.shared.result import Err, Ok, Result


class DeleteLecturerProfileUseCase:
    def __init__(
        self,
        repository: LecturerProfileRepository,
        is_referenced: Callable[[str], bool],
    ) -> None:
        self.repository = repository
        self.is_referenced = is_referenced

    def execute(self, key: tuple[str, ...]) -> Result[None, ResourceError]:
        entity = self.repository.get_by_user_id(key[0])
        if entity is None:
            return Err(ResourceNotFound("Lecturer"))
        if self.is_referenced(key[0]):
            return Err(
                ResourceConflict(
                    "Lecturer is referenced by teaching or grading records"
                )
            )
        return self._write(lambda: self.repository.remove(entity))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Ok(callback())
        except StorageConflict:
            return Err(ResourceConflict("Lecturer conflicts with existing data"))
