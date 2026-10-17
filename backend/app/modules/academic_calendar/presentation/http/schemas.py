from datetime import date
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.modules.academic_calendar.domain.enums import (
    AcademicYearStatus,
    SemesterStatus,
)


class CreateAcademicYearBody(BaseModel):
    code: str = Field(min_length=9, max_length=9)
    start_year: int = Field(ge=1000, le=9999)
    end_year: int = Field(ge=1000, le=9999)
    start_date: date
    end_date: date


class UpdateAcademicYearBody(BaseModel):
    code: str | None = Field(default=None, min_length=9, max_length=9)
    start_year: int | None = Field(default=None, ge=1000, le=9999)
    end_year: int | None = Field(default=None, ge=1000, le=9999)
    start_date: date | None = None
    end_date: date | None = None
    status: AcademicYearStatus | None = None

    @model_validator(mode="after")
    def validate_patch(self):
        if not self.model_fields_set or any(
            getattr(self, key) is None for key in self.model_fields_set
        ):
            raise ValueError("Provide at least one non-null field")
        return self


class AcademicYearResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    code: str
    start_year: int
    end_year: int
    start_date: date
    end_date: date
    status: AcademicYearStatus


class AcademicYearListResponse(BaseModel):
    items: list[AcademicYearResponse]
    page: int
    limit: int
    total: int


class CreateSemesterBody(BaseModel):
    academic_year_id: UUID
    semester_no: int = Field(ge=1, le=32767)
    name: str = Field(min_length=1, max_length=50)
    start_date: date
    end_date: date

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        result = value.strip()
        if not result:
            raise ValueError("Semester name cannot be blank")
        return result


class UpdateSemesterBody(BaseModel):
    semester_no: int | None = Field(default=None, ge=1, le=32767)
    name: str | None = Field(default=None, min_length=1, max_length=50)
    start_date: date | None = None
    end_date: date | None = None
    status: SemesterStatus | None = None

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str | None) -> str | None:
        if value is not None:
            result = value.strip()
            if not result:
                raise ValueError("Semester name cannot be blank")
            return result
        return value

    @model_validator(mode="after")
    def validate_patch(self):
        if not self.model_fields_set or any(
            getattr(self, key) is None for key in self.model_fields_set
        ):
            raise ValueError("Provide at least one non-null field")
        return self


class SemesterResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    academic_year_id: str
    semester_no: int
    name: str
    start_date: date
    end_date: date
    status: SemesterStatus


class SemesterListResponse(BaseModel):
    items: list[SemesterResponse]
    page: int
    limit: int
    total: int
