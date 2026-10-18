from datetime import date
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.modules.course_class.domain.enums import ClassSessionStatus


class CreateClassSessionBody(BaseModel):
    course_class_id: UUID
    class_schedule_id: UUID
    lecturer_id: UUID
    room_id: UUID
    start_period_no: int = Field(ge=1, le=32767)
    end_period_no: int = Field(ge=1, le=32767)
    session_date: date
    topic: str = Field(default="", max_length=255, min_length=1)
    status: ClassSessionStatus = Field(default=ClassSessionStatus.SCHEDULED)


class UpdateClassSessionBody(BaseModel):
    course_class_id: UUID | None = Field(default=None)
    class_schedule_id: UUID | None = Field(default=None)
    lecturer_id: UUID | None = Field(default=None)
    room_id: UUID | None = Field(default=None)
    start_period_no: int | None = Field(default=None, ge=1, le=32767)
    end_period_no: int | None = Field(default=None, ge=1, le=32767)
    session_date: date | None = Field(default=None)
    topic: str | None = Field(default=None, max_length=255, min_length=1)
    status: ClassSessionStatus | None = Field(default=None)

    @model_validator(mode="after")
    def check_fields(self):
        if not self.model_fields_set or any(
            getattr(self, field) is None and field not in {}
            for field in self.model_fields_set
        ):
            raise ValueError("Provide at least one valid field")
        return self


class ClassSessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    course_class_id: str
    class_schedule_id: str
    lecturer_id: str
    room_id: str
    start_period_no: int
    end_period_no: int
    session_date: date
    topic: str
    status: ClassSessionStatus


class ClassSessionListResponse(BaseModel):
    items: list[ClassSessionResponse]
    page: int
    limit: int
    total: int
