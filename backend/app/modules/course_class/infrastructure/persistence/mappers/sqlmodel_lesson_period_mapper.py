from app.modules.course_class.domain.entities.lesson_period import LessonPeriod
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_lesson_period import (
    SqlModelLessonPeriod,
)


class SqlModelLessonPeriodMapper:
    @staticmethod
    def to_model(entity: LessonPeriod) -> SqlModelLessonPeriod:
        return SqlModelLessonPeriod.model_validate(
            {
                "period_no": entity.period_no,
                "name": entity.name,
                "start_time": entity.start_time,
                "end_time": entity.end_time,
            }
        )

    @staticmethod
    def to_domain(record: SqlModelLessonPeriod) -> LessonPeriod:
        return LessonPeriod(
            period_no=record.period_no,
            name=record.name,
            start_time=record.start_time,
            end_time=record.end_time,
        )
