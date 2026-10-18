"""Simple operations for room."""

from app.modules.room.domain.entities.room import Room
from app.modules.room.domain.repositories.room_repository import RoomRepository
from app.shared.resource_errors import (
    ResourceError,
    ResourceNotFound,
)
from app.shared.result import Err, Ok, Result


class GetRoomUseCase:
    def __init__(self, repository: RoomRepository) -> None:
        self.repository = repository

    def execute(self, key: tuple[str, ...]) -> Result[Room, ResourceError]:
        entity = self.repository.get_by_id(key[0])
        return Ok(entity) if entity is not None else Err(ResourceNotFound("Room"))
