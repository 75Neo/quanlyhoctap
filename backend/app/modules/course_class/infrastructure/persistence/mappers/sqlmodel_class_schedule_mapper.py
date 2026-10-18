from app.modules.course_class.domain.entities.class_schedule import ClassSchedule
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_class_schedule import (
    SqlModelClassSchedule,
)


class SqlModelClassScheduleMapper:
    @staticmethod
    def to_model(entity: ClassSchedule) -> SqlModelClassSchedule:
        return SqlModelClassSchedule.model_validate(
            {
                "id": entity.id,
                "course_class_id": entity.course_class_id,
                "room_id": entity.room_id,
                "day_of_week": entity.day_of_week,
                "start_period_no": entity.start_period_no,
                "end_period_no": entity.end_period_no,
                "start_date": entity.start_date,
                "end_date": entity.end_date,
            }
        )

    @staticmethod
    def to_domain(record: SqlModelClassSchedule) -> ClassSchedule:
        return ClassSchedule(
            id=str(record.id),
            course_class_id=str(record.course_class_id),
            room_id=str(record.room_id),
            day_of_week=record.day_of_week,
            start_period_no=record.start_period_no,
            end_period_no=record.end_period_no,
            start_date=record.start_date,
            end_date=record.end_date,
        )
