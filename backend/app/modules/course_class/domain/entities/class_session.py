from dataclasses import dataclass
from datetime import date

from app.modules.course_class.domain.types import ClassSessionStatus


@dataclass
class ClassSession:
    id: str
    course_class_id: str
    class_schedule_id: str
    lecturer_id: str
    room_id: str
    start_period_no: int
    end_period_no: int
    session_date: date
    topic: str
    status: ClassSessionStatus
