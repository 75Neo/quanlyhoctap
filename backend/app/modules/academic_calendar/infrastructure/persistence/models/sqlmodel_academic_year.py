from datetime import date
from uuid import UUID, uuid4

import sqlalchemy as sa
from sqlmodel import Enum, Field, SQLModel

from app.modules.academic_calendar.domain.enums import AcademicYearStatus


class SqlModelAcademicYear(SQLModel, table=True):
    __tablename__ = "academic_year"
    __table_args__ = (
        sa.UniqueConstraint("code", name="uq_academic_year_code"),
        sa.CheckConstraint("start_year < end_year", name="ck_academic_year_years"),
        sa.CheckConstraint("start_date < end_date", name="ck_academic_year_dates"),
    )

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    code: str = Field(max_length=9)
    start_year: int = Field(sa_type=sa.SmallInteger())
    end_year: int = Field(sa_type=sa.SmallInteger())
    start_date: date
    end_date: date
    status: AcademicYearStatus = Field(
        sa_type=Enum(AcademicYearStatus, name="academic_year_status")
    )
