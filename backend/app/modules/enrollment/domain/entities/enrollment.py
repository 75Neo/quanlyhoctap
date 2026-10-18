from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from app.modules.enrollment.domain.enums import CourseResult, EnrollmentStatus


@dataclass
class Enrollment:
    id: str
    student_id: str
    course_class_id: str
    registration_period_id: str
    status: EnrollmentStatus
    registered_at: datetime
    cancelled_at: datetime | None
    final_score: Decimal | None
    letter_grade: str | None
    result: CourseResult | None
