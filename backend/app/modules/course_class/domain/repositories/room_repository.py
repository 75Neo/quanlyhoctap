from typing import Protocol

from app.modules.course_class.domain.entities.room import Room
from app.modules.course_class.domain.types.room_status import RoomStatus


class RoomRepository(Protocol):
    def get_by_id(self, id: str) -> Room | None: ...
    def list_page(
        self,
        page: int,
        limit: int,
        *,
        status: RoomStatus | None = None,
        search: str | None = None,
    ) -> list[Room]: ...
    def count(
        self, *, status: RoomStatus | None = None, search: str | None = None
    ) -> int: ...
    def add(self, entity: Room) -> Room: ...
    def update(self, entity: Room) -> Room: ...
    def remove(self, entity: Room) -> None: ...
