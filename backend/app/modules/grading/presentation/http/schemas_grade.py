from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class CreateGradeBody(BaseModel):
    enrollment_id: UUID
    grade_component_id: UUID
    score: Decimal = Field(ge=0, le=10, decimal_places=2)


class UpdateGradeBody(BaseModel):
    score: Decimal | None = Field(default=None, ge=0, le=10, decimal_places=2)

    @model_validator(mode="after")
    def check_fields(self):
        if not self.model_fields_set or any(
            getattr(self, field) is None and field not in {}
            for field in self.model_fields_set
        ):
            raise ValueError("Provide at least one valid field")
        return self


class GradeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    enrollment_id: str
    grade_component_id: str
    score: Decimal
    updated_by: str
    updated_at: datetime


class GradeListResponse(BaseModel):
    items: list[GradeResponse]
    page: int
    limit: int
    total: int
