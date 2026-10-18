from datetime import time

from pydantic import BaseModel, ConfigDict, Field, model_validator


class CreateLessonPeriodBody(BaseModel):
    period_no: int = Field(ge=1, le=32767)
    name: str = Field(max_length=30, min_length=1)
    start_time: time
    end_time: time


class UpdateLessonPeriodBody(BaseModel):
    name: str | None = Field(default=None, max_length=30, min_length=1)
    start_time: time | None = Field(default=None)
    end_time: time | None = Field(default=None)

    @model_validator(mode="after")
    def check_fields(self):
        if not self.model_fields_set or any(
            getattr(self, field) is None and field not in {}
            for field in self.model_fields_set
        ):
            raise ValueError("Provide at least one valid field")
        return self


class LessonPeriodResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    period_no: int
    name: str
    start_time: time
    end_time: time


class LessonPeriodListResponse(BaseModel):
    items: list[LessonPeriodResponse]
    page: int
    limit: int
    total: int
