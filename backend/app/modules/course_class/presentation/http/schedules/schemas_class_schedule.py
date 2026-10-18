from datetime import date
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class CreateClassScheduleBody(BaseModel):
    course_class_id: UUID
    room_id: UUID
    day_of_week: int = Field(ge=1, le=7)
    start_period_no: int = Field(ge=1, le=32767)
    end_period_no: int = Field(ge=1, le=32767)
    start_date: date
    end_date: date


class UpdateClassScheduleBody(BaseModel):
    course_class_id: UUID | None = Field(default=None)
    room_id: UUID | None = Field(default=None)
    day_of_week: int | None = Field(default=None, ge=1, le=7)
    start_period_no: int | None = Field(default=None, ge=1, le=32767)
    end_period_no: int | None = Field(default=None, ge=1, le=32767)
    start_date: date | None = Field(default=None)
    end_date: date | None = Field(default=None)

    @model_validator(mode="after")
    def check_fields(self):
        if not self.model_fields_set or any(
            getattr(self, field) is None and field not in {}
            for field in self.model_fields_set
        ):
            raise ValueError("Provide at least one valid field")
        return self


class ClassScheduleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    course_class_id: str
    room_id: str
    day_of_week: int
    start_period_no: int
    end_period_no: int
    start_date: date
    end_date: date


class ClassScheduleListResponse(BaseModel):
    items: list[ClassScheduleResponse]
    page: int
    limit: int
    total: int
