from dataclasses import dataclass
from datetime import datetime

from app.modules.course_class.domain.enums import AttendanceStatus


@dataclass
class Attendance:
    class_session_id: str
    enrollment_id: str
    status: AttendanceStatus
    note: str
    marked_by: str
    marked_at: datetime
    updated_at: datetime
