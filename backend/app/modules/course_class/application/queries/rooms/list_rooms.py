"""Simple operations for room."""

from dataclasses import dataclass

from app.modules.course_class.domain.entities.room import Room
from app.modules.course_class.domain.repositories.room_repository import RoomRepository
from app.modules.course_class.domain.types.room_status import RoomStatus
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListRooms:
    page: int
    limit: int
    status: RoomStatus | None = None
    search: str | None = None


class ListRoomsHandler:
    def __init__(self, repository: RoomRepository) -> None:
        self.repository = repository

    def handle(self, query: ListRooms) -> Page[Room]:
        return Page(
            items=self.repository.list_page(
                query.page, query.limit, status=query.status, search=query.search
            ),
            total=self.repository.count(status=query.status, search=query.search),
        )
