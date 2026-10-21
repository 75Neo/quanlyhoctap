"""Public read-only schemas for students and assigned lecturers."""

from datetime import date
from decimal import Decimal

from pydantic import BaseModel

from app.modules.enrollment.presentation.http.enrollments_schemas_enrollment import (
    EnrollmentResponse,
)


class GradeComponentResult(BaseModel):
    component_id: str
    name: str
    weight: Decimal
    max_score: Decimal
    score: Decimal | None


class PublishedResult(EnrollmentResponse):
    components: list[GradeComponentResult]


class AcademicSummary(BaseModel):
    published_courses: int
    earned_credits: int
    gpa_4: Decimal | None


class EnrollmentSummary(BaseModel):
    total: int
    registered: int
    completed: int
    cancelled: int


class LearningProgress(BaseModel):
    curriculum_id: str
    name: str
    total_credits: int
    earned_credits: int
    remaining_credits: int
    completion_percentage: float
    required_credits: int
    required_completed_credits: int
    elective_completed_credits: int


class CurriculumCourseProgress(BaseModel):
    course_id: str
    course_code: str
    course_name: str
    credits: int
    is_required: bool
    course_group: str
    recommended_semester: int
    completed: bool


class CurriculumProgress(BaseModel):
    curriculum: LearningProgress
    courses: list[CurriculumCourseProgress]


class CalendarEvent(BaseModel):
    id: str
    course_class_id: str
    class_code: str
    date: date
    room_id: str
    start_period_no: int
    end_period_no: int
    status: str
    kind: str
    topic: str | None = None
    exam_type: str | None = None


class ClassRosterStudent(BaseModel):
    student_code: str
    full_name: str
    email: str
    status: str
