"""Public interface of the enrollment module (registration periods and enrollments).

Other modules import from here only; everything else in the package is private.
Persistence models are exported solely for read-side SQL queries in other modules.
"""

from app.modules.enrollment.application.queries.enrollments.get_enrollment import (
    GetEnrollment,
    GetEnrollmentHandler,
)
from app.modules.enrollment.domain.entities.enrollment import Enrollment
from app.modules.enrollment.domain.types import CourseResult, EnrollmentStatus
from app.modules.enrollment.infrastructure.adapters.dependency_queries import (
    SqlModelEnrollmentDependencies,
)
from app.modules.enrollment.infrastructure.adapters.registration_dependency_queries import (
    SqlModelRegistrationDependencies,
)
from app.modules.enrollment.infrastructure.persistence.mappers.sqlmodel_enrollment_mapper import (
    SqlModelEnrollmentMapper,
)
from app.modules.enrollment.infrastructure.persistence.models.sqlmodel_enrollment import (
    SqlModelEnrollment,
)
from app.modules.enrollment.infrastructure.persistence.repositories.sqlmodel_enrollment_repository import (
    SqlModelEnrollmentRepository,
)

__all__ = [
    "CourseResult",
    "Enrollment",
    "EnrollmentStatus",
    "GetEnrollment",
    "GetEnrollmentHandler",
    "SqlModelEnrollment",
    "SqlModelEnrollmentDependencies",
    "SqlModelEnrollmentMapper",
    "SqlModelEnrollmentRepository",
    "SqlModelRegistrationDependencies",
]
