from datetime import time

import sqlalchemy as sa
from sqlmodel import Field, SQLModel


class SqlModelLessonPeriod(SQLModel, table=True):
    __tablename__ = "lesson_period"

    period_no: int = Field(primary_key=True, sa_type=sa.SmallInteger())
    name: str = Field(max_length=30)
    start_time: time = Field()
    end_time: time = Field()
