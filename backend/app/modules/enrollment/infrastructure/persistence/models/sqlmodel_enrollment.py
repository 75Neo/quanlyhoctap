from datetime import datetime
from decimal import Decimal
from uuid import UUID

import sqlalchemy as sa
from sqlmodel import Enum, Field, SQLModel

from app.modules.enrollment.domain.types import CourseResult, EnrollmentStatus


class SqlModelEnrollment(SQLModel, table=True):
    __tablename__ = "enrollment"
    __table_args__ = (
        sa.UniqueConstraint(
            "student_id", "course_class_id", name="uq_enrollment_student_class"
        ),
    )

    id: UUID = Field(primary_key=True)
    student_id: UUID = Field()
    course_class_id: UUID = Field()
    registration_period_id: UUID = Field(
        foreign_key="registration_period.id", ondelete="RESTRICT"
    )
    status: EnrollmentStatus = Field(
        sa_type=Enum(EnrollmentStatus, name="enrollment_status")
    )
    registered_at: datetime = Field(sa_type=sa.DateTime(timezone=True))
    cancelled_at: datetime | None = Field(
        default=None, sa_type=sa.DateTime(timezone=True)
    )
    final_score: Decimal | None = Field(default=None, sa_type=sa.Numeric(5, 2))
    letter_grade: str | None = Field(default=None, max_length=2)
    result: CourseResult | None = Field(
        default=None, sa_type=Enum(CourseResult, name="course_result")
    )
