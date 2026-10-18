"""Simple operations for room."""

from app.modules.room.domain.entities.room import Room
from app.modules.room.domain.repositories.room_repository import RoomRepository


class ListRoomsUseCase:
    def __init__(self, repository: RoomRepository) -> None:
        self.repository = repository

    def execute(self, page: int, limit: int) -> tuple[list[Room], int]:
        return self.repository.list_page(page, limit), self.repository.count()
