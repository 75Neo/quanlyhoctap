from dataclasses import dataclass
from datetime import datetime

from app.modules.course.domain.enums import CourseStatus


@dataclass
class Course:
    id: str
    code: str
    name: str
    credits: int
    description: str
    status: CourseStatus
    created_at: datetime
    updated_at: datetime
