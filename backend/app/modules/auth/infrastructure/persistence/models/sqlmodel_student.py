from datetime import date
from uuid import UUID

import sqlalchemy as sa
from sqlmodel import Enum, Field, SQLModel

from app.modules.auth.domain.types import StudentStatus


class SqlModelStudent(SQLModel, table=True):
    __tablename__ = "student"

    user_id: UUID = Field(
        sa_column=sa.Column(
            sa.Uuid(),
            sa.ForeignKey("user.id", ondelete="CASCADE"),
            primary_key=True,
        )
    )
    curriculum_id: UUID = Field(index=True)
    student_code: str = Field(max_length=20, unique=True)
    enrollment_date: date
    status: StudentStatus = Field(sa_type=Enum(StudentStatus, name="student_status"))
