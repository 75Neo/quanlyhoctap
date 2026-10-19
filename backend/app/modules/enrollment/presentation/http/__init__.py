from app.modules.enrollment.presentation.http.enrollments_router import (
    enrollment_router,
    student_enrollment_router,
)
from app.modules.enrollment.presentation.http.periods_router import (
    registration_period_router,
)

__all__ = [
    "enrollment_router",
    "registration_period_router",
    "student_enrollment_router",
]
