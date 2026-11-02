"""HTTP adapters of the enrollment module; only the routers are exported."""

from app.modules.enrollment.presentation.http.enrollments.router import (
    enrollment_router,
    student_enrollment_router,
)
from app.modules.enrollment.presentation.http.periods.router import (
    registration_period_router,
)

__all__ = [
    "enrollment_router",
    "registration_period_router",
    "student_enrollment_router",
]
