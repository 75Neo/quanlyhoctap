"""Read-only queries exposed by the schedule module."""

from uuid import UUID

from sqlmodel import Session, col, select

from app.modules.course_class.infrastructure.persistence.models.sqlmodel_class_schedule import (
    SqlModelClassSchedule,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_class_session import (
    SqlModelClassSession,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_exam_schedule import (
    SqlModelExamSchedule,
)


class SqlModelScheduleDependencies:
    def __init__(self, session: Session) -> None:
        self.session = session

    def has_room(self, room_id: str) -> bool:
        uid = UUID(room_id)
        return any(
            self.session.exec(select(model.id).where(col(model.room_id) == uid)).first()
            is not None
            for model in (
                SqlModelClassSchedule,
                SqlModelClassSession,
                SqlModelExamSchedule,
            )
        )

    def has_course_class(self, course_class_id: str) -> bool:
        uid = UUID(course_class_id)
        return any(
            self.session.exec(
                select(model.id).where(col(model.course_class_id) == uid)
            ).first()
            is not None
            for model in (
                SqlModelClassSchedule,
                SqlModelClassSession,
                SqlModelExamSchedule,
            )
        )

    def has_class_schedule(self, class_schedule_id: str) -> bool:
        return (
            self.session.exec(
                select(SqlModelClassSession.id).where(
                    col(SqlModelClassSession.class_schedule_id)
                    == UUID(class_schedule_id)
                )
            ).first()
            is not None
        )

    def has_course_class_lecturer_session(
        self, course_class_id: str, lecturer_id: str
    ) -> bool:
        return (
            self.session.exec(
                select(SqlModelClassSession.id).where(
                    col(SqlModelClassSession.course_class_id) == UUID(course_class_id),
                    col(SqlModelClassSession.lecturer_id) == UUID(lecturer_id),
                )
            ).first()
            is not None
        )

    def has_lecturer_session(self, lecturer_id: str) -> bool:
        return (
            self.session.exec(
                select(SqlModelClassSession.id).where(
                    col(SqlModelClassSession.lecturer_id) == UUID(lecturer_id)
                )
            ).first()
            is not None
        )
