from collections.abc import Mapping
from typing import Any
from uuid import UUID

from sqlmodel import Session, col, select

from app.modules.auth.infrastructure.persistence.repositories.sqlmodel_lecturer_profile_repository import (
    SqlModelLecturerProfileRepository,
)
from app.modules.course_class.domain.enums import CourseClassStatus, GradingStatus
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_course_class import (
    SqlModelCourseClass,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_course_class_repository import (
    SqlModelCourseClassRepository,
)
from app.modules.enrollment.domain.enums import EnrollmentStatus
from app.modules.enrollment.infrastructure.persistence.repositories.sqlmodel_enrollment_repository import (
    SqlModelEnrollmentRepository,
)
from app.modules.schedule.domain.enums import ClassSessionStatus
from app.modules.schedule.infrastructure.persistence.repositories.sqlmodel_class_session_repository import (
    SqlModelClassSessionRepository,
)


def lecturer_teaches_session(
    session: Session, class_session_id: str, lecturer_id: str
) -> bool:
    class_session = SqlModelClassSessionRepository(session).get_by_id(class_session_id)
    return class_session is not None and class_session.lecturer_id == lecturer_id


def validate_attendance(session: Session, values: Mapping[str, Any]) -> str | None:
    class_session = None
    enrollment = None
    value = values.get("class_session_id")
    if value is not None:
        class_session = SqlModelClassSessionRepository(session).get_by_id(str(value))
        if class_session is None:
            return "class_session_id references a missing or incompatible class_session"
    value = values.get("enrollment_id")
    if value is not None:
        enrollment = SqlModelEnrollmentRepository(session).get_by_id(str(value))
        if enrollment is None:
            return "enrollment_id references a missing or incompatible enrollment"
    if (
        class_session is not None
        and enrollment is not None
        and class_session.course_class_id != enrollment.course_class_id
    ):
        return "enrollment does not belong to the class session's course class"
    if enrollment is not None and enrollment.status != EnrollmentStatus.REGISTERED:
        return "attendance requires an active enrollment"
    if (
        class_session is not None
        and class_session.status == ClassSessionStatus.CANCELLED
    ):
        return "cannot mark attendance for a cancelled session"
    if class_session is not None:
        session.exec(
            select(SqlModelCourseClass)
            .where(col(SqlModelCourseClass.id) == UUID(class_session.course_class_id))
            .with_for_update()
            .execution_options(populate_existing=True)
        ).first()
        course_class = SqlModelCourseClassRepository(session).get_by_id(
            class_session.course_class_id
        )
        if (
            course_class is None
            or course_class.status == CourseClassStatus.CANCELLED
            or course_class.grading_status == GradingStatus.FINALIZED
        ):
            return "attendance cannot be changed for a cancelled or finalized class"
    value = values.get("marked_by")
    if value is not None:
        exists = (
            SqlModelLecturerProfileRepository(session).get_by_user_id(str(value))
            is not None
        )
        if not exists:
            return "marked_by references a missing or incompatible lecturer"
    return None
