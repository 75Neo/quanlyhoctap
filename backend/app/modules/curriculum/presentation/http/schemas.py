from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.modules.curriculum.domain.enums import CurriculumStatus


class CreateCurriculumBody(BaseModel):
    code: str = Field(min_length=1, max_length=30)
    name: str = Field(min_length=1, max_length=150)

    @field_validator("code", "name")
    @classmethod
    def strip_and_reject_empty(cls, value: str) -> str:
        result = value.strip()
        if not result:
            raise ValueError("Value cannot be blank")
        return result


class UpdateCurriculumBody(BaseModel):
    code: str | None = Field(default=None, min_length=1, max_length=30)
    name: str | None = Field(default=None, min_length=1, max_length=150)
    status: CurriculumStatus | None = None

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


class CurriculumResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    code: str
    name: str
    version_no: int
    total_credits: int
    status: CurriculumStatus
    created_at: datetime
    updated_at: datetime


class CurriculumListResponse(BaseModel):
    items: list[CurriculumResponse]
    page: int
    limit: int
    total: int


class AddCurriculumCourseBody(BaseModel):
    course_id: UUID
    recommended_semester: int = Field(ge=1, le=32767)
    is_required: bool
    course_group: str = Field(default="", max_length=50)


class UpdateCurriculumCourseBody(BaseModel):
    recommended_semester: int = Field(ge=1, le=32767)
    is_required: bool
    course_group: str = Field(default="", max_length=50)


class CurriculumCourseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    curriculum_id: str
    course_id: str
    recommended_semester: int
    is_required: bool
    course_group: str
