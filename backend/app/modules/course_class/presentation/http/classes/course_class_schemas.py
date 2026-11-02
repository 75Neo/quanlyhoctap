from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.modules.course_class.domain.types import CourseClassStatus, GradingStatus


class CreateCourseClassScheduleBody(BaseModel):
    room_id: UUID
    day_of_week: int = Field(ge=1, le=7)
    start_period_no: int = Field(ge=1, le=32767)
    end_period_no: int = Field(ge=1, le=32767)
    start_date: date
    end_date: date


class CreateCourseClassBody(BaseModel):
    course_id: UUID
    semester_id: UUID
    class_code: str = Field(max_length=30, min_length=1)
    capacity: int = Field(ge=1, le=32767)
    status: CourseClassStatus = Field(default=CourseClassStatus.DRAFT)
    schedules: list[CreateCourseClassScheduleBody] = Field(default_factory=list)


class UpdateCourseClassBody(BaseModel):
    course_id: UUID | None = Field(default=None)
    semester_id: UUID | None = Field(default=None)
    class_code: str | None = Field(default=None, max_length=30, min_length=1)
    capacity: int | None = Field(default=None, ge=1, le=32767)
    status: CourseClassStatus | None = Field(default=None)

    @model_validator(mode="after")
    def check_fields(self):
        if not self.model_fields_set or any(
            getattr(self, field) is None for field in self.model_fields_set
        ):
            raise ValueError("Provide at least one valid field")
        return self


class CourseClassResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    course_id: str
    semester_id: str
    class_code: str
    capacity: int
    status: CourseClassStatus
    grading_status: GradingStatus
    finalized_by: str | None
    finalized_at: datetime | None
    created_at: datetime
    updated_at: datetime


class CourseClassListResponse(BaseModel):
    items: list[CourseClassResponse]
    page: int
    limit: int
    total: int
