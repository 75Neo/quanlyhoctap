from dataclasses import dataclass
from datetime import datetime


@dataclass
class TeachingAssignment:
    course_class_id: str
    lecturer_id: str
    assigned_at: datetime
