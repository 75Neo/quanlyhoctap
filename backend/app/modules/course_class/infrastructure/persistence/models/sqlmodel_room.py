from uuid import UUID

import sqlalchemy as sa
from sqlmodel import Enum, Field, SQLModel

from app.modules.course_class.domain.enums import RoomStatus


class SqlModelRoom(SQLModel, table=True):
    __tablename__ = "room"

    id: UUID = Field(primary_key=True)
    code: str = Field(unique=True, max_length=20)
    building: str = Field(max_length=100)
    capacity: int = Field(sa_type=sa.SmallInteger())
    status: RoomStatus = Field(sa_type=Enum(RoomStatus, name="room_status"))
