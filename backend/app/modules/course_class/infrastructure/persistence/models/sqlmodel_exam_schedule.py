from datetime import date
from uuid import UUID

import sqlalchemy as sa
from sqlmodel import Enum, Field, SQLModel

from app.modules.course_class.domain.types import ExamScheduleStatus, ExamType


class SqlModelExamSchedule(SQLModel, table=True):
    __tablename__ = "exam_schedule"

    id: UUID = Field(primary_key=True)
    course_class_id: UUID = Field(foreign_key="course_class.id", ondelete="RESTRICT")
    room_id: UUID = Field(foreign_key="room.id", ondelete="RESTRICT")
    start_period_no: int = Field(
        foreign_key="lesson_period.period_no", sa_type=sa.SmallInteger()
    )
    end_period_no: int = Field(
        foreign_key="lesson_period.period_no", sa_type=sa.SmallInteger()
    )
    type: ExamType = Field(sa_type=Enum(ExamType, name="exam_type"))
    exam_date: date = Field()
    status: ExamScheduleStatus = Field(
        sa_type=Enum(ExamScheduleStatus, name="exam_schedule_status")
    )
