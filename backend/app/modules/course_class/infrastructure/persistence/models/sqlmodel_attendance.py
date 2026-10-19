from datetime import datetime
from uuid import UUID

import sqlalchemy as sa
from sqlmodel import Enum, Field, SQLModel

from app.modules.course_class.domain.types import AttendanceStatus


class SqlModelAttendance(SQLModel, table=True):
    __tablename__ = "attendance"

    class_session_id: UUID = Field(
        primary_key=True, foreign_key="class_session.id", ondelete="RESTRICT"
    )
    enrollment_id: UUID = Field(primary_key=True)
    status: AttendanceStatus = Field(
        sa_type=Enum(AttendanceStatus, name="attendance_status")
    )
    note: str = Field(max_length=255)
    marked_by: UUID = Field()
    marked_at: datetime = Field(sa_type=sa.DateTime(timezone=True))
    updated_at: datetime = Field(sa_type=sa.DateTime(timezone=True))
