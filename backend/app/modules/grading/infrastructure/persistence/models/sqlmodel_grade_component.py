from decimal import Decimal
from uuid import UUID

import sqlalchemy as sa
from sqlmodel import Field, SQLModel


class SqlModelGradeComponent(SQLModel, table=True):
    __tablename__ = "grade_component"

    id: UUID = Field(primary_key=True)
    course_class_id: UUID = Field()
    name: str = Field(max_length=100)
    weight: Decimal = Field(sa_type=sa.Numeric(5, 2))
    max_score: Decimal = Field(sa_type=sa.Numeric(5, 2))
    display_order: int = Field(sa_type=sa.SmallInteger())
