"""Validate schedule references and room/time conflicts."""

from collections.abc import Mapping
from datetime import date
from typing import Any
from uuid import UUID

from sqlmodel import Session, col, or_, select

from app.modules.attendance.infrastructure.persistence.models.sqlmodel_attendance import (
    SqlModelAttendance,
)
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
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_teaching_assignment_repository import (
    SqlModelTeachingAssignmentRepository,
)
from app.modules.room.domain.enums import RoomStatus
from app.modules.room.infrastructure.persistence.models.sqlmodel_room import (
    SqlModelRoom,
)
from app.modules.room.infrastructure.persistence.repositories.sqlmodel_room_repository import (
    SqlModelRoomRepository,
)
from app.modules.schedule.domain.enums import ClassSessionStatus, ExamScheduleStatus
from app.modules.schedule.infrastructure.persistence.models.sqlmodel_class_schedule import (
    SqlModelClassSchedule,
)
from app.modules.schedule.infrastructure.persistence.models.sqlmodel_class_session import (
    SqlModelClassSession,
)
from app.modules.schedule.infrastructure.persistence.models.sqlmodel_exam_schedule import (
    SqlModelExamSchedule,
)
from app.modules.schedule.infrastructure.persistence.models.sqlmodel_lesson_period import (
    SqlModelLessonPeriod,
)
from app.modules.schedule.infrastructure.persistence.repositories.sqlmodel_class_schedule_repository import (
    SqlModelClassScheduleRepository,
)
from app.modules.schedule.infrastructure.persistence.repositories.sqlmodel_lesson_period_repository import (
    SqlModelLessonPeriodRepository,
)


def _periods_overlap(start: int, end: int, other_start: int, other_end: int) -> bool:
    return start <= other_end and other_start <= end


def _common_checks(session: Session, values: Mapping[str, Any]) -> str | None:
    # Coordinate schedule edits with class capacity and room availability edits.
    session.exec(
        select(SqlModelCourseClass)
        .where(col(SqlModelCourseClass.id) == UUID(str(values["course_class_id"])))
        .with_for_update()
        .execution_options(populate_existing=True)
    ).first()
    course_class = SqlModelCourseClassRepository(session).get_by_id(
        str(values["course_class_id"])
    )
    if course_class is None:
        return "course_class_id references a missing course class"
    if (
        course_class.status == CourseClassStatus.CANCELLED
        or course_class.grading_status == GradingStatus.FINALIZED
    ):
        return "cannot schedule a cancelled or finalized course class"
    session.exec(
        select(SqlModelRoom)
        .where(col(SqlModelRoom.id) == UUID(str(values["room_id"])))
        .with_for_update()
        .execution_options(populate_existing=True)
    ).first()
    room = SqlModelRoomRepository(session).get_by_id(str(values["room_id"]))
    if room is None or room.status != RoomStatus.AVAILABLE:
        return "room must exist and be available"
    if room.capacity < course_class.capacity:
        return "room capacity is smaller than course class capacity"
    start = int(values["start_period_no"])
    end = int(values["end_period_no"])
    periods = SqlModelLessonPeriodRepository(session)
    if start > end:
        return "start_period_no must not exceed end_period_no"
    if (
        periods.get_by_period_no(str(start)) is None
        or periods.get_by_period_no(str(end)) is None
    ):
        return "lesson period does not exist"
    return None


def _room_conflict(
    session: Session,
    values: Mapping[str, Any],
    *,
    on_date: date | None = None,
    date_range: tuple[date, date] | None = None,
    weekday: int | None = None,
    kind: str,
) -> str | None:
    room_id = UUID(str(values["room_id"]))
    course_class_id = UUID(str(values["course_class_id"]))
    record_id = str(values.get("id"))
    start, end = int(values["start_period_no"]), int(values["end_period_no"])

    for row in session.exec(
        select(SqlModelClassSchedule)
        .join(
            SqlModelCourseClass,
            col(SqlModelClassSchedule.course_class_id) == col(SqlModelCourseClass.id),
        )
        .where(
            col(SqlModelCourseClass.status) != CourseClassStatus.CANCELLED,
            or_(
                col(SqlModelClassSchedule.room_id) == room_id,
                col(SqlModelClassSchedule.course_class_id) == course_class_id,
            ),
        )
    ):
        if kind == "schedule" and str(row.id) == record_id:
            continue
        if kind == "session" and str(row.id) == str(values["class_schedule_id"]):
            # A class session is generated from its own recurring schedule.
            continue
        if not _periods_overlap(start, end, row.start_period_no, row.end_period_no):
            continue
        if on_date is not None:
            clash = (
                row.start_date <= on_date <= row.end_date
                and row.day_of_week == on_date.isoweekday()
            )
        else:
            assert date_range is not None and weekday is not None
            clash = (
                row.day_of_week == weekday
                and row.start_date <= date_range[1]
                and date_range[0] <= row.end_date
            )
        if clash:
            return "room or course class already has a class schedule at this time"

    for row in session.exec(
        select(SqlModelClassSession)
        .join(
            SqlModelCourseClass,
            col(SqlModelClassSession.course_class_id) == col(SqlModelCourseClass.id),
        )
        .where(
            col(SqlModelCourseClass.status) != CourseClassStatus.CANCELLED,
            or_(
                col(SqlModelClassSession.room_id) == room_id,
                col(SqlModelClassSession.course_class_id) == course_class_id,
            ),
        )
    ):
        if row.status == ClassSessionStatus.CANCELLED or (
            kind == "session" and str(row.id) == record_id
        ):
            continue
        if not _periods_overlap(start, end, row.start_period_no, row.end_period_no):
            continue
        clash = on_date == row.session_date or (
            date_range is not None
            and date_range[0] <= row.session_date <= date_range[1]
            and row.session_date.isoweekday() == weekday
        )
        if clash:
            if kind == "schedule" and str(row.class_schedule_id) == record_id:
                continue
            return "room or course class already has a session at this time"

    for row in session.exec(
        select(SqlModelExamSchedule)
        .join(
            SqlModelCourseClass,
            col(SqlModelExamSchedule.course_class_id) == col(SqlModelCourseClass.id),
        )
        .where(
            col(SqlModelCourseClass.status) != CourseClassStatus.CANCELLED,
            or_(
                col(SqlModelExamSchedule.room_id) == room_id,
                col(SqlModelExamSchedule.course_class_id) == course_class_id,
            ),
        )
    ):
        if row.status == ExamScheduleStatus.CANCELLED or (
            kind == "exam" and str(row.id) == record_id
        ):
            continue
        if not _periods_overlap(start, end, row.start_period_no, row.end_period_no):
            continue
        clash = on_date == row.exam_date or (
            date_range is not None
            and date_range[0] <= row.exam_date <= date_range[1]
            and row.exam_date.isoweekday() == weekday
        )
        if clash:
            return "room or course class already has an exam at this time"
    return None


def validate_class_schedule(session: Session, values: Mapping[str, Any]) -> str | None:
    if values.get("id") is not None:
        stored = session.get(SqlModelClassSchedule, UUID(str(values["id"])))
        if stored is not None:
            changed = any(
                str(values[field]) != str(getattr(stored, field))
                for field in (
                    "course_class_id",
                    "room_id",
                    "day_of_week",
                    "start_period_no",
                    "end_period_no",
                    "start_date",
                    "end_date",
                )
            )
            if (
                changed
                and session.exec(
                    select(SqlModelClassSession.id).where(
                        col(SqlModelClassSession.class_schedule_id) == stored.id
                    )
                ).first()
                is not None
            ):
                return "cannot change a recurring schedule after sessions are generated"
    error = _common_checks(session, values)
    if error:
        return error
    start_date, end_date = values["start_date"], values["end_date"]
    if start_date > end_date:
        return "start_date must not exceed end_date"
    return _room_conflict(
        session,
        values,
        kind="schedule",
        date_range=(start_date, end_date),
        weekday=int(values["day_of_week"]),
    )


def validate_class_session(session: Session, values: Mapping[str, Any]) -> str | None:
    if values.get("id") is not None:
        stored = session.get(SqlModelClassSession, UUID(str(values["id"])))
        if stored is not None:
            attendance_exists = (
                session.exec(
                    select(SqlModelAttendance.class_session_id).where(
                        col(SqlModelAttendance.class_session_id) == stored.id
                    )
                ).first()
                is not None
            )
            locked_fields = (
                "course_class_id",
                "class_schedule_id",
                "lecturer_id",
                "room_id",
                "start_period_no",
                "end_period_no",
                "session_date",
            )
            if attendance_exists and (
                any(
                    str(values[field]) != str(getattr(stored, field))
                    for field in locked_fields
                )
                or values["status"] == ClassSessionStatus.CANCELLED
            ):
                return "cannot move or cancel a session after attendance is recorded"
    error = _common_checks(session, values)
    if error:
        return error
    schedule = SqlModelClassScheduleRepository(session).get_by_id(
        str(values["class_schedule_id"])
    )
    if schedule is None or schedule.course_class_id != str(values["course_class_id"]):
        return "class schedule must belong to this course class"
    if (
        schedule.room_id != str(values["room_id"])
        or schedule.start_period_no != values["start_period_no"]
        or schedule.end_period_no != values["end_period_no"]
    ):
        return "session room and periods must match its recurring schedule"
    session_date = values["session_date"]
    if (
        not (schedule.start_date <= session_date <= schedule.end_date)
        or session_date.isoweekday() != schedule.day_of_week
    ):
        return "session date must match the recurring class schedule"
    lecturer_id = str(values["lecturer_id"])
    if SqlModelLecturerProfileRepository(session).get_by_user_id(lecturer_id) is None:
        return "lecturer_id references a missing lecturer"
    if (
        SqlModelTeachingAssignmentRepository(
            session
        ).get_by_course_class_id_and_lecturer_id(
            str(values["course_class_id"]), lecturer_id
        )
        is None
    ):
        return "lecturer must be assigned to the course class"
    if values["status"] == ClassSessionStatus.CANCELLED:
        return None
    return _room_conflict(session, values, kind="session", on_date=session_date)


def validate_exam_schedule(session: Session, values: Mapping[str, Any]) -> str | None:
    error = _common_checks(session, values)
    if error:
        return error
    if values["status"] == ExamScheduleStatus.CANCELLED:
        return None
    return _room_conflict(session, values, kind="exam", on_date=values["exam_date"])


def validate_lesson_period(session: Session, values: Mapping[str, Any]) -> str | None:
    if values["start_time"] >= values["end_time"]:
        return "lesson period start_time must precede end_time"
    period_no = int(values["period_no"])
    current = session.get(SqlModelLessonPeriod, period_no)
    if current is not None and (
        values["start_time"] != current.start_time
        or values["end_time"] != current.end_time
    ):
        for model in (
            SqlModelClassSchedule,
            SqlModelClassSession,
            SqlModelExamSchedule,
        ):
            if (
                session.exec(
                    select(model.start_period_no).where(
                        col(model.start_period_no) <= period_no,
                        col(model.end_period_no) >= period_no,
                    )
                ).first()
                is not None
            ):
                return "cannot change the time of a lesson period in use"
    return None
