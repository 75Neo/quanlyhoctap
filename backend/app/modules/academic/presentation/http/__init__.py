"""HTTP adapters of the academic module; only the routers are exported."""

from app.modules.academic.presentation.http.calendar.router import (
    academic_year_router,
    semester_router,
)
from app.modules.academic.presentation.http.courses.router import course_router
from app.modules.academic.presentation.http.curriculums.router import curriculum_router

__all__ = [
    "academic_year_router",
    "course_router",
    "curriculum_router",
    "semester_router",
]
