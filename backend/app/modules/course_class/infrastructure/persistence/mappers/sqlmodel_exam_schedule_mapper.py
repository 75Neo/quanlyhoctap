from app.modules.course_class.domain.entities.exam_schedule import ExamSchedule
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_exam_schedule import (
    SqlModelExamSchedule,
)


class SqlModelExamScheduleMapper:
    @staticmethod
    def to_model(entity: ExamSchedule) -> SqlModelExamSchedule:
        return SqlModelExamSchedule.model_validate(
            {
                "id": entity.id,
                "course_class_id": entity.course_class_id,
                "room_id": entity.room_id,
                "start_period_no": entity.start_period_no,
                "end_period_no": entity.end_period_no,
                "type": entity.type,
                "exam_date": entity.exam_date,
                "status": entity.status,
            }
        )

    @staticmethod
    def to_domain(record: SqlModelExamSchedule) -> ExamSchedule:
        return ExamSchedule(
            id=str(record.id),
            course_class_id=str(record.course_class_id),
            room_id=str(record.room_id),
            start_period_no=record.start_period_no,
            end_period_no=record.end_period_no,
            type=record.type,
            exam_date=record.exam_date,
            status=record.status,
        )
