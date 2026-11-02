from collections.abc import Mapping
from typing import Any
from uuid import UUID

from returns.pipeline import is_successful
from returns.result import Success
from sqlmodel import Session, col, select

from app.modules.auth.api import GetLecturerProfile, GetLecturerProfileHandler
from app.modules.course_class.domain.types import (
    ClassSessionStatus,
    CourseClassStatus,
    GradingStatus,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_course_class import (
    SqlModelCourseClass,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_class_session_repository import (
    SqlModelClassSessionRepository,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_course_class_repository import (
    SqlModelCourseClassRepository,
)
from app.modules.enrollment.api import (
    EnrollmentStatus,
    GetEnrollment,
    GetEnrollmentHandler,
)


def lecturer_teaches_session(
    session: Session, class_session_id: str, lecturer_id: str
) -> bool:
    class_session = SqlModelClassSessionRepository(session).get_by_id(class_session_id)
    return class_session is not None and class_session.lecturer_id == lecturer_id


def validate_attendance(
    session: Session,
    values: Mapping[str, Any],
    enrollment_get: GetEnrollmentHandler,
    lecturer_get: GetLecturerProfileHandler,
) -> str | None:
    class_session = None
    enrollment = None
    value = values.get("class_session_id")
    if value is not None:
        class_session = SqlModelClassSessionRepository(session).get_by_id(str(value))
        if class_session is None:
            return "class_session_id references a missing or incompatible class_session"
    value = values.get("enrollment_id")
    if value is not None:
        result = enrollment_get.handle(GetEnrollment((str(value),)))
        if not is_successful(result):
            return "enrollment_id references a missing or incompatible enrollment"
        enrollment = result.unwrap()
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
        exists = isinstance(
            lecturer_get.handle(GetLecturerProfile((str(value),))), Success
        )
        if not exists:
            return "marked_by references a missing or incompatible lecturer"
    return None
