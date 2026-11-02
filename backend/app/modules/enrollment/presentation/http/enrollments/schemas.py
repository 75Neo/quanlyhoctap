from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.modules.enrollment.domain.types import CourseResult, EnrollmentStatus


class CreateEnrollmentBody(BaseModel):
    student_id: UUID
    course_class_id: UUID
    registration_period_id: UUID


class UpdateEnrollmentBody(BaseModel):
    registration_period_id: UUID | None = Field(default=None)

    @model_validator(mode="after")
    def check_fields(self):
        if not self.model_fields_set or any(
            getattr(self, field) is None and field not in {}
            for field in self.model_fields_set
        ):
            raise ValueError("Provide at least one valid field")
        return self


class EnrollmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    student_id: str
    course_class_id: str
    registration_period_id: str
    status: EnrollmentStatus
    registered_at: datetime
    cancelled_at: datetime | None
    final_score: Decimal | None
    letter_grade: str | None
    result: CourseResult | None
    class_code: str | None = None
    course_id: str | None = None
    course_code: str | None = None
    course_name: str | None = None
    credits: int | None = None
    semester_id: str | None = None
    lecturers: list[dict[str, str]] | None = None


class EnrollmentListResponse(BaseModel):
    items: list[EnrollmentResponse]
    page: int
    limit: int
    total: int
