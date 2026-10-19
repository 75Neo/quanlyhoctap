from dataclasses import dataclass
from datetime import datetime

from app.modules.course_class.domain.types import CourseClassStatus, GradingStatus


@dataclass
class CourseClass:
    id: str
    course_id: str
    semester_id: str
    class_code: str
    capacity: int
    status: CourseClassStatus
    grading_status: GradingStatus
    finalized_by: str | None
    finalized_at: datetime | None
    created_at: datetime
    updated_at: datetime
