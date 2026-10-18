from app.modules.course_class.domain.entities.class_session import ClassSession
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_class_session import (
    SqlModelClassSession,
)


class SqlModelClassSessionMapper:
    @staticmethod
    def to_model(entity: ClassSession) -> SqlModelClassSession:
        return SqlModelClassSession.model_validate(
            {
                "id": entity.id,
                "course_class_id": entity.course_class_id,
                "class_schedule_id": entity.class_schedule_id,
                "lecturer_id": entity.lecturer_id,
                "room_id": entity.room_id,
                "start_period_no": entity.start_period_no,
                "end_period_no": entity.end_period_no,
                "session_date": entity.session_date,
                "topic": entity.topic,
                "status": entity.status,
            }
        )

    @staticmethod
    def to_domain(record: SqlModelClassSession) -> ClassSession:
        return ClassSession(
            id=str(record.id),
            course_class_id=str(record.course_class_id),
            class_schedule_id=str(record.class_schedule_id),
            lecturer_id=str(record.lecturer_id),
            room_id=str(record.room_id),
            start_period_no=record.start_period_no,
            end_period_no=record.end_period_no,
            session_date=record.session_date,
            topic=record.topic,
            status=record.status,
        )
