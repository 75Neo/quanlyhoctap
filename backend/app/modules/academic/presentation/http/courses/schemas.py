from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.modules.academic.domain.enums import CourseStatus


class CreateCourseBody(BaseModel):
    code: str = Field(min_length=1, max_length=20)
    name: str = Field(min_length=1, max_length=150)
    credits: int = Field(ge=1, le=32767)
    description: str = ""

    @field_validator("code", "name")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Value cannot be blank")
        return value


class UpdateCourseBody(BaseModel):
    code: str | None = Field(default=None, min_length=1, max_length=20)
    name: str | None = Field(default=None, min_length=1, max_length=150)
    credits: int | None = Field(default=None, ge=1, le=32767)
    description: str | None = None
    status: CourseStatus | None = None

    @field_validator("code", "name")
    @classmethod
    def strip_required_text(cls, value: str | None) -> str | None:
        if value is not None:
            value = value.strip()
            if not value:
                raise ValueError("Value cannot be blank")
        return value

    @model_validator(mode="after")
    def validate_patch(self):
        if not self.model_fields_set or any(
            getattr(self, field) is None for field in self.model_fields_set
        ):
            raise ValueError("Provide at least one non-null field")
        return self


class CourseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    code: str
    name: str
    credits: int
    description: str
    status: CourseStatus
    created_at: datetime
    updated_at: datetime


class CourseListResponse(BaseModel):
    items: list[CourseResponse]
    page: int
    limit: int
    total: int


class AddCoursePrerequisiteBody(BaseModel):
    prerequisite_course_id: UUID
    minimum_grade: str = Field(min_length=1, max_length=2)


class UpdateCoursePrerequisiteBody(BaseModel):
    minimum_grade: str = Field(min_length=1, max_length=2)


class CoursePrerequisiteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    course_id: str
    prerequisite_course_id: str
    minimum_grade: str
