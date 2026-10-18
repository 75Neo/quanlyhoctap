from dataclasses import dataclass

from app.modules.room.domain.enums import RoomStatus


@dataclass
class Room:
    id: str
    code: str
    building: str
    capacity: int
    status: RoomStatus
