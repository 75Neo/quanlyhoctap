from uuid import UUID

import sqlalchemy as sa
from sqlmodel import Field, SQLModel


class SqlModelCoursePrerequisite(SQLModel, table=True):
    __tablename__ = "course_prerequisite"
    __table_args__ = (
        sa.CheckConstraint(
            "course_id <> prerequisite_course_id",
            name="ck_course_prerequisite_not_self",
        ),
    )

    course_id: UUID = Field(
        foreign_key="course.id", primary_key=True, ondelete="RESTRICT"
    )
    prerequisite_course_id: UUID = Field(
        foreign_key="course.id", primary_key=True, ondelete="RESTRICT", index=True
    )
    minimum_grade: str = Field(max_length=2)
