from datetime import datetime
from uuid import UUID

import sqlalchemy as sa
from sqlmodel import Enum, Field, SQLModel

from app.modules.registration.domain.enums import RegistrationPeriodStatus


class SqlModelRegistrationPeriod(SQLModel, table=True):
    __tablename__ = "registration_period"

    id: UUID = Field(primary_key=True)
    semester_id: UUID = Field()
    name: str = Field(max_length=100)
    start_at: datetime = Field(sa_type=sa.DateTime(timezone=True))
    end_at: datetime = Field(sa_type=sa.DateTime(timezone=True))
    cancel_until: datetime = Field(sa_type=sa.DateTime(timezone=True))
    max_credits: int = Field(sa_type=sa.SmallInteger())
    status: RegistrationPeriodStatus = Field(
        sa_type=Enum(RegistrationPeriodStatus, name="registration_period_status")
    )
