from dataclasses import dataclass

from app.modules.course_class.domain.types import RoomStatus


@dataclass
class Room:
    id: str
    code: str
    building: str
    capacity: int
    status: RoomStatus
