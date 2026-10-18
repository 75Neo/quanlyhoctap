from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.modules.registration.domain.enums import RegistrationPeriodStatus


class CreateRegistrationPeriodBody(BaseModel):
    semester_id: UUID
    name: str = Field(max_length=100, min_length=1)
    start_at: datetime
    end_at: datetime
    cancel_until: datetime
    max_credits: int = Field(ge=1, le=32767)


class UpdateRegistrationPeriodBody(BaseModel):
    semester_id: UUID | None = Field(default=None)
    name: str | None = Field(default=None, max_length=100, min_length=1)
    start_at: datetime | None = Field(default=None)
    end_at: datetime | None = Field(default=None)
    cancel_until: datetime | None = Field(default=None)
    max_credits: int | None = Field(default=None, ge=1, le=32767)

    @model_validator(mode="after")
    def check_fields(self):
        if not self.model_fields_set or any(
            getattr(self, field) is None and field not in {}
            for field in self.model_fields_set
        ):
            raise ValueError("Provide at least one valid field")
        return self


class RegistrationPeriodResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    semester_id: str
    name: str
    start_at: datetime
    end_at: datetime
    cancel_until: datetime
    max_credits: int
    status: RegistrationPeriodStatus


class RegistrationPeriodListResponse(BaseModel):
    items: list[RegistrationPeriodResponse]
    page: int
    limit: int
    total: int
