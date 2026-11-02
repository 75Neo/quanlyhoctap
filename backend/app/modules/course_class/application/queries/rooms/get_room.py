"""Simple operations for room."""

from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.course_class.domain.entities.room import Room
from app.modules.course_class.domain.repositories.room_repository import RoomRepository
from app.shared.errors import (
    ResourceError,
    ResourceNotFound,
)


@dataclass(frozen=True, slots=True)
class GetRoom:
    key: tuple[str, ...]


class GetRoomHandler:
    def __init__(self, repository: RoomRepository) -> None:
        self.repository = repository

    def handle(self, query: GetRoom) -> Result[Room, ResourceError]:
        entity = self.repository.get_by_id(query.key[0])
        return (
            Success(entity) if entity is not None else Failure(ResourceNotFound("Room"))
        )
