from dataclasses import dataclass
from datetime import date


@dataclass
class ClassSchedule:
    id: str
    course_class_id: str
    room_id: str
    day_of_week: int
    start_period_no: int
    end_period_no: int
    start_date: date
    end_date: date
