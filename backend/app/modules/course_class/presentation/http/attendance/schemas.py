from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.modules.course_class.domain.types import AttendanceStatus


class CreateAttendanceBody(BaseModel):
    class_session_id: UUID
    enrollment_id: UUID
    status: AttendanceStatus
    note: str = Field(default="", max_length=255)


class UpdateAttendanceBody(BaseModel):
    status: AttendanceStatus | None = Field(default=None)
    note: str | None = Field(default=None, max_length=255)

    @model_validator(mode="after")
    def check_fields(self):
        if not self.model_fields_set or any(
            getattr(self, field) is None for field in self.model_fields_set
        ):
            raise ValueError("Provide at least one valid field")
        return self


class AttendanceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    class_session_id: str
    enrollment_id: str
    status: AttendanceStatus
    note: str
    marked_by: str
    marked_at: datetime
    updated_at: datetime


class AttendanceListResponse(BaseModel):
    items: list[AttendanceResponse]
    page: int
    limit: int
    total: int
