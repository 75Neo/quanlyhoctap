"""Request and response schemas for the existing student/lecturer profiles."""

from datetime import date
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.modules.auth.domain.enums import LecturerStatus, StudentStatus


class CreateStudentProfileBody(BaseModel):
    user_id: UUID
    curriculum_id: UUID
    student_code: str = Field(min_length=1, max_length=20)
    enrollment_date: date
    student_status: StudentStatus = StudentStatus.ACTIVE


class UpdateStudentProfileBody(BaseModel):
    curriculum_id: UUID | None = None
    student_code: str | None = Field(default=None, min_length=1, max_length=20)
    enrollment_date: date | None = None
    student_status: StudentStatus | None = None

    @model_validator(mode="after")
    def nonempty(self):
        if not self.model_fields_set or any(
            getattr(self, key) is None for key in self.model_fields_set
        ):
            raise ValueError("Provide at least one non-null field")
        return self


class StudentProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: str
    curriculum_id: str
    student_code: str
    enrollment_date: date
    student_status: StudentStatus


class StudentProfileListResponse(BaseModel):
    items: list[StudentProfileResponse]
    page: int
    limit: int
    total: int


class CreateLecturerProfileBody(BaseModel):
    user_id: UUID
    lecturer_code: str = Field(min_length=1, max_length=20)
    academic_title: str = Field(max_length=100)
    lecturer_status: LecturerStatus = LecturerStatus.ACTIVE


class UpdateLecturerProfileBody(BaseModel):
    lecturer_code: str | None = Field(default=None, min_length=1, max_length=20)
    academic_title: str | None = Field(default=None, max_length=100)
    lecturer_status: LecturerStatus | None = None

    @model_validator(mode="after")
    def nonempty(self):
        if not self.model_fields_set or any(
            getattr(self, key) is None for key in self.model_fields_set
        ):
            raise ValueError("Provide at least one non-null field")
        return self


class LecturerProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: str
    lecturer_code: str
    academic_title: str
    lecturer_status: LecturerStatus


class LecturerProfileListResponse(BaseModel):
    items: list[LecturerProfileResponse]
    page: int
    limit: int
    total: int
