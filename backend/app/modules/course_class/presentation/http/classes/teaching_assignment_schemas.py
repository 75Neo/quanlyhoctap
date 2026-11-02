from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class CreateTeachingAssignmentBody(BaseModel):
    course_class_id: UUID
    lecturer_id: UUID


class TeachingAssignmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    course_class_id: str
    lecturer_id: str
    assigned_at: datetime


class TeachingAssignmentListResponse(BaseModel):
    items: list[TeachingAssignmentResponse]
    page: int
    limit: int
    total: int
