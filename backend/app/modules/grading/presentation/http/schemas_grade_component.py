from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.modules.grading.domain.types.grading_scale import MAX_SCORE


class CreateGradeComponentBody(BaseModel):
    course_class_id: UUID
    name: str = Field(max_length=100, min_length=1)
    weight: Decimal = Field(gt=0, le=100)
    max_score: Decimal = Field(default=MAX_SCORE, ge=10, le=10)
    display_order: int = Field(ge=1, le=32767)


class UpdateGradeComponentBody(BaseModel):
    name: str | None = Field(default=None, max_length=100, min_length=1)
    weight: Decimal | None = Field(default=None, gt=0, le=100)
    max_score: Decimal | None = Field(default=None, ge=10, le=10)
    display_order: int | None = Field(default=None, ge=1, le=32767)

    @model_validator(mode="after")
    def check_fields(self):
        if not self.model_fields_set or any(
            getattr(self, field) is None and field not in {}
            for field in self.model_fields_set
        ):
            raise ValueError("Provide at least one valid field")
        return self


class GradeComponentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    course_class_id: str
    name: str
    weight: Decimal
    max_score: Decimal
    display_order: int


class GradeComponentListResponse(BaseModel):
    items: list[GradeComponentResponse]
    page: int
    limit: int
    total: int
