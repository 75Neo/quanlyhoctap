from app.modules.academic.presentation.http.calendar_router import (
    academic_year_router,
    semester_router,
)
from app.modules.academic.presentation.http.courses_router import course_router
from app.modules.academic.presentation.http.curriculums_dependencies_create_curriculum import (
    CreateCurriculumDependency,
    get_create_curriculum_use_case,
)
from app.modules.academic.presentation.http.curriculums_dependencies_use_cases import (
    CurriculumUseCasesDependency,
    get_curriculum_use_cases,
)
from app.modules.academic.presentation.http.curriculums_router import curriculum_router

__all__ = [
    "CreateCurriculumDependency",
    "CurriculumUseCasesDependency",
    "academic_year_router",
    "course_router",
    "curriculum_router",
    "get_create_curriculum_use_case",
    "get_curriculum_use_cases",
    "semester_router",
]
