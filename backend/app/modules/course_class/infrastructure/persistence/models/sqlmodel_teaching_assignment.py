from datetime import datetime
from uuid import UUID

import sqlalchemy as sa
from sqlmodel import Field, SQLModel


class SqlModelTeachingAssignment(SQLModel, table=True):
    __tablename__ = "teaching_assignment"

    course_class_id: UUID = Field(primary_key=True, foreign_key="course_class.id")
    lecturer_id: UUID = Field(primary_key=True)
    assigned_at: datetime = Field(sa_type=sa.DateTime(timezone=True))
