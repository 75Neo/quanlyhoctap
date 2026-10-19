from collections.abc import Mapping
from typing import Any

from sqlmodel import Session

from app.modules.academic.application.use_cases.curriculums_get_curriculum import (
    GetCurriculumUseCase,
)
from app.modules.auth.domain.types import Role
from app.modules.auth.infrastructure.persistence.repositories import (
    SqlModelUserRepository,
)
from app.modules.auth.infrastructure.persistence.repositories.sqlmodel_lecturer_profile_repository import (
    SqlModelLecturerProfileRepository,
)
from app.modules.auth.infrastructure.persistence.repositories.sqlmodel_student_profile_repository import (
    SqlModelStudentProfileRepository,
)
from app.shared.result import Ok


def validate_student(
    session: Session, values: Mapping[str, Any], curriculum_get: GetCurriculumUseCase
) -> str | None:
    value = values.get("user_id")
    if value is not None:
        user = SqlModelUserRepository(session).get_user_by_id(str(value))
        exists = user is not None and user.role is Role.STUDENT
        if not exists:
            return "user_id references a missing or incompatible student_user"
    value = values.get("curriculum_id")
    if value is not None:
        exists = isinstance(curriculum_get.execute(str(value)), Ok)
        if not exists:
            return "curriculum_id references a missing or incompatible curriculum"
    return None


def validate_lecturer(session: Session, values: Mapping[str, Any]) -> str | None:
    value = values.get("user_id")
    if value is not None:
        user = SqlModelUserRepository(session).get_user_by_id(str(value))
        exists = user is not None and user.role is Role.LECTURER
        if not exists:
            return "user_id references a missing or incompatible lecturer_user"
    return None


def can_change_user_role(session: Session, user_id: str, role: Role) -> bool:
    if (
        role != Role.STUDENT
        and SqlModelStudentProfileRepository(session).get_by_user_id(user_id)
        is not None
    ):
        return False
    return not (
        role != Role.LECTURER
        and SqlModelLecturerProfileRepository(session).get_by_user_id(user_id)
        is not None
    )
