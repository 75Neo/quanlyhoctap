from datetime import date
from uuid import UUID

import sqlalchemy as sa
from sqlmodel import Enum, Field, SQLModel

from app.modules.course_class.domain.types import ClassSessionStatus


class SqlModelClassSession(SQLModel, table=True):
    __tablename__ = "class_session"

    id: UUID = Field(primary_key=True)
    course_class_id: UUID = Field(foreign_key="course_class.id", ondelete="RESTRICT")
    class_schedule_id: UUID = Field(foreign_key="class_schedule.id")
    lecturer_id: UUID = Field()
    room_id: UUID = Field(foreign_key="room.id", ondelete="RESTRICT")
    start_period_no: int = Field(
        foreign_key="lesson_period.period_no", sa_type=sa.SmallInteger()
    )
    end_period_no: int = Field(
        foreign_key="lesson_period.period_no", sa_type=sa.SmallInteger()
    )
    session_date: date = Field()
    topic: str = Field(max_length=255)
    status: ClassSessionStatus = Field(
        sa_type=Enum(ClassSessionStatus, name="class_session_status")
    )
