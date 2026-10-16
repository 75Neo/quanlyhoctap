from uuid import UUID

import sqlalchemy as sa
from sqlmodel import Enum, Field, SQLModel

from app.modules.auth.domain.enums import LecturerStatus


class SqlModelLecturer(SQLModel, table=True):
    __tablename__ = "lecturer"

    user_id: UUID = Field(
        sa_column=sa.Column(
            sa.Uuid(),
            sa.ForeignKey("user.id", ondelete="CASCADE"),
            primary_key=True,
        )
    )
    lecturer_code: str = Field(max_length=20, unique=True)
    academic_title: str = Field(max_length=100)
    status: LecturerStatus = Field(sa_type=Enum(LecturerStatus, name="lecturer_status"))
