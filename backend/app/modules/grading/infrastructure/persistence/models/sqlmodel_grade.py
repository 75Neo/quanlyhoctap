from datetime import datetime
from decimal import Decimal
from uuid import UUID

import sqlalchemy as sa
from sqlmodel import Field, SQLModel


class SqlModelGrade(SQLModel, table=True):
    __tablename__ = "grade"

    enrollment_id: UUID = Field(primary_key=True)
    grade_component_id: UUID = Field(primary_key=True, foreign_key="grade_component.id")
    score: Decimal = Field(sa_type=sa.Numeric(5, 2))
    updated_by: UUID = Field()
    updated_at: datetime = Field(sa_type=sa.DateTime(timezone=True))
