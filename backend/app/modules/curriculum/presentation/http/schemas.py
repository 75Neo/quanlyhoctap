from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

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
