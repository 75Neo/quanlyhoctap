from datetime import date
from uuid import UUID, uuid4

import sqlalchemy as sa
from sqlmodel import Enum, Field, SQLModel

from app.modules.academic_calendar.domain.enums import SemesterStatus


class SqlModelSemester(SQLModel, table=True):
    __tablename__ = "semester"
    __table_args__ = (
        sa.UniqueConstraint(
            "academic_year_id", "semester_no", name="uq_semester_year_number"
        ),
        sa.CheckConstraint("semester_no > 0", name="ck_semester_number"),
        sa.CheckConstraint("start_date < end_date", name="ck_semester_dates"),
    )

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    academic_year_id: UUID = Field(foreign_key="academic_year.id", ondelete="RESTRICT")
    semester_no: int = Field(sa_type=sa.SmallInteger())
    name: str = Field(max_length=50)
    start_date: date
    end_date: date
    status: SemesterStatus = Field(sa_type=Enum(SemesterStatus, name="semester_status"))
