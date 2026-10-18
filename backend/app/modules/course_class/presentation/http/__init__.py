from .attendance import (
    attendance_router,
)
from .classes import course_class_router, teaching_assignment_router
from .rooms import room_router
from .schedules import (
    class_schedule_router,
    class_session_router,
    exam_schedule_router,
    lesson_period_router,
)

__all__ = [
    "attendance_router",
    "class_schedule_router",
    "class_session_router",
    "course_class_router",
    "exam_schedule_router",
    "lesson_period_router",
    "room_router",
    "teaching_assignment_router",
]
