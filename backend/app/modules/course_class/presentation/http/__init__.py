from app.modules.course_class.presentation.http.attendance_router import (
    attendance_router,
)
from app.modules.course_class.presentation.http.classes_router import (
    course_class_router,
    teaching_assignment_router,
)
from app.modules.course_class.presentation.http.rooms_router import room_router
from app.modules.course_class.presentation.http.schedules_router import (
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
