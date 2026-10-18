from .enrollments import (
    enrollment_router,
    student_enrollment_router,
)
from .periods import (
    registration_period_router,
)

__all__ = [
    "enrollment_router",
    "registration_period_router",
    "student_enrollment_router",
]
