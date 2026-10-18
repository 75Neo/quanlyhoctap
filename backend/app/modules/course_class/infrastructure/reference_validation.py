from collections.abc import Mapping
from typing import Any
from uuid import UUID

from sqlmodel import Session, col, func, select

from app.modules.academic_calendar.infrastructure.persistence.repositories import (
    SqlModelSemesterRepository,
)
from app.modules.auth.infrastructure.persistence.repositories.sqlmodel_lecturer_profile_repository import (
    SqlModelLecturerProfileRepository,
)
from app.modules.course.domain.enums import CourseStatus
from app.modules.course.infrastructure.persistence.repositories import (
    SqlModelCourseRepository,
)
from app.modules.course_class.domain.enums import CourseClassStatus, GradingStatus
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_course_class import (
    SqlModelCourseClass,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_teaching_assignment import (
    SqlModelTeachingAssignment,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_course_class_repository import (
    SqlModelCourseClassRepository,
)
from app.modules.enrollment.domain.enums import EnrollmentStatus
from app.modules.enrollment.infrastructure.persistence.models.sqlmodel_enrollment import (
    SqlModelEnrollment,
)
from app.modules.grading.infrastructure.persistence.models.sqlmodel_grade_component import (
    SqlModelGradeComponent,
)
from app.modules.room.infrastructure.persistence.models.sqlmodel_room import (
    SqlModelRoom,
)
from app.modules.schedule.infrastructure.persistence.models.sqlmodel_class_schedule import (
    SqlModelClassSchedule,
)
from app.modules.schedule.infrastructure.persistence.models.sqlmodel_class_session import (
    SqlModelClassSession,
)
from app.modules.schedule.infrastructure.persistence.models.sqlmodel_exam_schedule import (
    SqlModelExamSchedule,
)


def validate_course_class(session: Session, values: Mapping[str, Any]) -> str | None:
    value = values.get("course_id")
    if value is not None:
        course = SqlModelCourseRepository(session).get_by_id(str(value))
        if course is None or course.status != CourseStatus.ACTIVE:
            return "course_id must reference an active course"
    value = values.get("semester_id")
    if value is not None:
        exists = SqlModelSemesterRepository(session).get_by_id(str(value)) is not None
        if not exists:
            return "semester_id references a missing or incompatible semester"
    value = values.get("finalized_by")
    if value is not None:
        exists = (
            SqlModelLecturerProfileRepository(session).get_by_user_id(str(value))
            is not None
        )
        if not exists:
            return "finalized_by references a missing or incompatible lecturer"
    if values.get("id") is not None:
        session.exec(
            select(SqlModelCourseClass)
            .where(col(SqlModelCourseClass.id) == UUID(str(values["id"])))
            .with_for_update()
            .execution_options(populate_existing=True)
        ).first()
        stored = SqlModelCourseClassRepository(session).get_by_id(str(values["id"]))
        if stored is not None:
            if (
                stored.status == CourseClassStatus.CANCELLED
                and values["status"] != CourseClassStatus.CANCELLED
            ):
                return "cannot reopen a cancelled course class"
            if values["capacity"] > stored.capacity:
                room_ids: set[UUID] = set()
                for model in (
                    SqlModelClassSchedule,
                    SqlModelClassSession,
                    SqlModelExamSchedule,
                ):
                    room_ids.update(
                        session.exec(
                            select(model.room_id).where(
                                col(model.course_class_id) == UUID(stored.id)
                            )
                        ).all()
                    )
                for room_id in room_ids:
                    room = session.get(SqlModelRoom, room_id)
                    if room is None or room.capacity < values["capacity"]:
                        return "class capacity exceeds a room assigned to its schedule"
            enrollments = session.exec(
                select(func.count())
                .select_from(SqlModelEnrollment)
                .where(
                    col(SqlModelEnrollment.course_class_id) == UUID(stored.id),
                    col(SqlModelEnrollment.status) == EnrollmentStatus.REGISTERED,
                )
            ).one()
            if values["capacity"] < enrollments:
                return "class capacity cannot be smaller than enrolled student count"
            if values["status"] == CourseClassStatus.CANCELLED and enrollments:
                return "cannot cancel a course class with active enrollments"
            if (
                str(values["course_id"]) != stored.course_id
                or str(values["semester_id"]) != stored.semester_id
            ):
                for model in (
                    SqlModelEnrollment,
                    SqlModelTeachingAssignment,
                    SqlModelClassSchedule,
                    SqlModelClassSession,
                    SqlModelExamSchedule,
                    SqlModelGradeComponent,
                ):
                    if (
                        session.exec(
                            select(model.course_class_id).where(
                                col(model.course_class_id) == UUID(stored.id)
                            )
                        ).first()
                        is not None
                    ):
                        return "cannot change course or semester after class resources exist"
    return None


def validate_teaching_assignment(
    session: Session, values: Mapping[str, Any]
) -> str | None:
    value = values.get("course_class_id")
    if value is not None:
        course_class = SqlModelCourseClassRepository(session).get_by_id(str(value))
        if (
            course_class is None
            or course_class.status == CourseClassStatus.CANCELLED
            or course_class.grading_status == GradingStatus.FINALIZED
        ):
            return "course_class_id references a missing or incompatible course_class"
    value = values.get("lecturer_id")
    if value is not None:
        exists = (
            SqlModelLecturerProfileRepository(session).get_by_user_id(str(value))
            is not None
        )
        if not exists:
            return "lecturer_id references a missing or incompatible lecturer"
    return None
