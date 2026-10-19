from uuid import UUID

import sqlalchemy as sa
from sqlmodel import Field, SQLModel


class SqlModelCurriculumCourse(SQLModel, table=True):
    __tablename__ = "curriculum_course"
    __table_args__ = (
        sa.CheckConstraint(
            "recommended_semester >= 1", name="ck_curriculum_course_semester_positive"
        ),
    )

    curriculum_id: UUID = Field(
        foreign_key="curriculum.id", ondelete="CASCADE", primary_key=True
    )
    course_id: UUID = Field(
        primary_key=True, foreign_key="course.id", ondelete="RESTRICT"
    )
    recommended_semester: int = Field(ge=1, le=32767, sa_type=sa.SmallInteger())
    is_required: bool
    course_group: str = Field(default="", max_length=50)
