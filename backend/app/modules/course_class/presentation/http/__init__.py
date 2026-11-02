"""HTTP adapters of the course_class module; only the routers are exported."""

from app.modules.course_class.presentation.http.attendance.router import (
    attendance_router,
)
from app.modules.course_class.presentation.http.classes.router import (
    course_class_router,
    teaching_assignment_router,
)
from app.modules.course_class.presentation.http.rooms.router import room_router
from app.modules.course_class.presentation.http.schedules.router import (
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
