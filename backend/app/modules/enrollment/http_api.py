"""Public HTTP schemas of the enrollment module reused by other modules' responses.

Only other modules' presentation layers import from here.
"""

from app.modules.enrollment.presentation.http.enrollments.schemas import (
    EnrollmentResponse,
)

__all__ = ["EnrollmentResponse"]
