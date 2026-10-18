"""Protect existing room reservations when editing room availability or capacity."""

from collections.abc import Mapping
from typing import Any
from uuid import UUID

from sqlmodel import Session, col, select

from app.modules.course_class.domain.enums import CourseClassStatus
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_course_class import (
    SqlModelCourseClass,
)
from app.modules.room.domain.enums import RoomStatus
from app.modules.room.infrastructure.persistence.models.sqlmodel_room import (
    SqlModelRoom,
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


def validate_room_update(session: Session, values: Mapping[str, Any]) -> str | None:
    room_id = UUID(str(values["id"]))
    current = session.exec(
        select(SqlModelRoom)
        .where(col(SqlModelRoom.id) == room_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    ).first()
    if current is None:
        return "room does not exist"
    if values["status"] == current.status and values["capacity"] >= current.capacity:
        return None

    class_ids: set[UUID] = set()
    for model in (
        SqlModelClassSchedule,
        SqlModelClassSession,
        SqlModelExamSchedule,
    ):
        query = (
            select(model.course_class_id)
            .join(
                SqlModelCourseClass,
                col(model.course_class_id) == col(SqlModelCourseClass.id),
            )
            .where(
                col(model.room_id) == room_id,
                col(SqlModelCourseClass.status) != CourseClassStatus.CANCELLED,
            )
        )
        if model is SqlModelClassSession:
            query = query.where(
                col(SqlModelClassSession.status) != ClassSessionStatus.CANCELLED
            )
        elif model is SqlModelExamSchedule:
            query = query.where(
                col(SqlModelExamSchedule.status) != ExamScheduleStatus.CANCELLED
            )
        class_ids.update(session.exec(query).all())
    if not class_ids:
        return None
    if values["status"] != RoomStatus.AVAILABLE:
        return "cannot make a room unavailable while it has scheduled activities"
    for class_id in class_ids:
        course_class = session.get(SqlModelCourseClass, class_id)
        if course_class is not None and values["capacity"] < course_class.capacity:
            return "room capacity cannot be smaller than a scheduled class capacity"
    return None
