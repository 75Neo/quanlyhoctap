from datetime import date
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.modules.course_class.domain.types import ExamScheduleStatus, ExamType


class CreateExamScheduleBody(BaseModel):
    course_class_id: UUID
    room_id: UUID
    start_period_no: int = Field(ge=1, le=32767)
    end_period_no: int = Field(ge=1, le=32767)
    type: ExamType
    exam_date: date
    status: ExamScheduleStatus = Field(default=ExamScheduleStatus.SCHEDULED)


class UpdateExamScheduleBody(BaseModel):
    course_class_id: UUID | None = Field(default=None)
    room_id: UUID | None = Field(default=None)
    start_period_no: int | None = Field(default=None, ge=1, le=32767)
    end_period_no: int | None = Field(default=None, ge=1, le=32767)
    type: ExamType | None = Field(default=None)
    exam_date: date | None = Field(default=None)
    status: ExamScheduleStatus | None = Field(default=None)

    @model_validator(mode="after")
    def check_fields(self):
        if not self.model_fields_set or any(
            getattr(self, field) is None and field not in {}
            for field in self.model_fields_set
        ):
            raise ValueError("Provide at least one valid field")
        return self


class ExamScheduleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    course_class_id: str
    room_id: str
    start_period_no: int
    end_period_no: int
    type: ExamType
    exam_date: date
    status: ExamScheduleStatus


class ExamScheduleListResponse(BaseModel):
    items: list[ExamScheduleResponse]
    page: int
    limit: int
    total: int
