from datetime import date
from uuid import UUID

import sqlalchemy as sa
from sqlmodel import Field, SQLModel


class SqlModelClassSchedule(SQLModel, table=True):
    __tablename__ = "class_schedule"

    id: UUID = Field(primary_key=True)
    course_class_id: UUID = Field()
    room_id: UUID = Field()
    day_of_week: int = Field(sa_type=sa.SmallInteger())
    start_period_no: int = Field(
        foreign_key="lesson_period.period_no", sa_type=sa.SmallInteger()
    )
    end_period_no: int = Field(
        foreign_key="lesson_period.period_no", sa_type=sa.SmallInteger()
    )
    start_date: date = Field()
    end_date: date = Field()
