from datetime import datetime
from uuid import UUID

import sqlalchemy as sa
from sqlmodel import Enum, Field, SQLModel

from app.modules.course_class.domain.enums import CourseClassStatus, GradingStatus


class SqlModelCourseClass(SQLModel, table=True):
    __tablename__ = "course_class"

    id: UUID = Field(primary_key=True)
    course_id: UUID = Field()
    semester_id: UUID = Field()
    class_code: str = Field(unique=True, max_length=30)
    capacity: int = Field(sa_type=sa.SmallInteger())
    status: CourseClassStatus = Field(
        sa_type=Enum(CourseClassStatus, name="course_class_status")
    )
    grading_status: GradingStatus = Field(
        sa_type=Enum(GradingStatus, name="grading_status")
    )
    finalized_by: UUID | None = Field(default=None)
    finalized_at: datetime | None = Field(
        default=None, sa_type=sa.DateTime(timezone=True)
    )
    created_at: datetime = Field(sa_type=sa.DateTime(timezone=True))
    updated_at: datetime = Field(sa_type=sa.DateTime(timezone=True))
