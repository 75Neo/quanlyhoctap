"""Public interface of the auth module: identities, profiles and HTTP access control.

Other modules import from here only; everything else in the package is private.
Persistence models are exported solely for read-side SQL queries in other modules.
"""

from app.modules.auth.application.queries.lecturers.get_lecturer_profile import (
    GetLecturerProfile,
    GetLecturerProfileHandler,
)
from app.modules.auth.domain.types import Role, StudentStatus, UserStatus
from app.modules.auth.infrastructure.persistence.models.sqlmodel_student import (
    SqlModelStudent,
)
from app.modules.auth.infrastructure.persistence.models.sqlmodel_user import (
    SqlModelUser,
)
from app.modules.auth.infrastructure.persistence.repositories.sqlmodel_lecturer_profile_repository import (
    SqlModelLecturerProfileRepository,
)
from app.modules.auth.infrastructure.persistence.repositories.sqlmodel_student_profile_repository import (
    SqlModelStudentProfileRepository,
)

__all__ = [
    "GetLecturerProfile",
    "GetLecturerProfileHandler",
    "Role",
    "SqlModelLecturerProfileRepository",
    "SqlModelStudent",
    "SqlModelStudentProfileRepository",
    "SqlModelUser",
    "StudentStatus",
    "UserStatus",
]
