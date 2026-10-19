"""Simple operations for room."""

from collections.abc import Callable

from app.modules.course_class.domain.repositories.room_repository import RoomRepository
from app.shared.resource_errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)
from app.shared.result import Err, Ok, Result


class DeleteRoomUseCase:
    def __init__(
        self, repository: RoomRepository, is_referenced: Callable[[str], bool]
    ) -> None:
        self.repository = repository
        self.is_referenced = is_referenced

    def execute(self, key: tuple[str, ...]) -> Result[None, ResourceError]:
        entity = self.repository.get_by_id(key[0])
        if entity is None:
            return Err(ResourceNotFound("Room"))
        if self.is_referenced(key[0]):
            return Err(ResourceConflict("Room is referenced by schedules"))
        return self._write(lambda: self.repository.remove(entity))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Ok(callback())
        except StorageConflict:
            return Err(ResourceConflict("Room conflicts with existing data"))
