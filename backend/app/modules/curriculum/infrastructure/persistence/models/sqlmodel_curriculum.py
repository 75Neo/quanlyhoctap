from datetime import datetime
from uuid import UUID, uuid4

import sqlalchemy as sa
from sqlmodel import Enum, Field, SQLModel

from app.modules.curriculum.domain.enums import CurriculumStatus


class SqlModelCurriculum(SQLModel, table=True):
    __tablename__ = "curriculum"
    __table_args__ = (sa.UniqueConstraint("code", name="uq_curriculum_code"),)

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    code: str = Field(max_length=30)
    name: str = Field(max_length=150)
    version_no: int = Field(sa_type=sa.SmallInteger())
    total_credits: int = Field(sa_type=sa.SmallInteger())
    status: CurriculumStatus = Field(
        sa_type=Enum(CurriculumStatus, name="curriculum_status")
    )
    created_at: datetime = Field(
        sa_column=sa.Column(
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        )
    )
    updated_at: datetime = Field(
        sa_column=sa.Column(
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            onupdate=sa.func.now(),
            nullable=False,
        )
    )
