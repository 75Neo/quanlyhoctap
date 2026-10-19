from datetime import datetime
from uuid import UUID, uuid4

import sqlalchemy as sa
from sqlmodel import Enum, Field, SQLModel

from app.modules.academic.domain.types import CourseStatus


class SqlModelCourse(SQLModel, table=True):
    __tablename__ = "course"
    __table_args__ = (
        sa.UniqueConstraint("code", name="uq_course_code"),
        sa.CheckConstraint("credits > 0", name="ck_course_credits_positive"),
    )

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    code: str = Field(max_length=20)
    name: str = Field(max_length=150)
    credits: int = Field(sa_type=sa.SmallInteger())
    description: str = Field(sa_type=sa.Text())
    status: CourseStatus = Field(sa_type=Enum(CourseStatus, name="course_status"))
    created_at: datetime = Field(
        sa_column=sa.Column(
            sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        )
    )
    updated_at: datetime = Field(
        sa_column=sa.Column(
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            onupdate=sa.func.now(),
            nullable=False,
        )
    )
