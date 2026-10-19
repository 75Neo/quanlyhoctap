from dataclasses import dataclass
from datetime import date

from app.modules.course_class.domain.types import ExamScheduleStatus, ExamType


@dataclass
class ExamSchedule:
    id: str
    course_class_id: str
    room_id: str
    start_period_no: int
    end_period_no: int
    type: ExamType
    exam_date: date
    status: ExamScheduleStatus
