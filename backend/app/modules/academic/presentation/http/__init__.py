from .calendar import academic_year_router, semester_router
from .courses import course_router
from .curriculums import curriculum_router

__all__ = [
    "academic_year_router",
    "course_router",
    "curriculum_router",
    "semester_router",
]
