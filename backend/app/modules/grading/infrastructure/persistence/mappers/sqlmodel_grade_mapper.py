from app.modules.grading.domain.entities.grade import Grade
from app.modules.grading.infrastructure.persistence.models.sqlmodel_grade import (
    SqlModelGrade,
)


class SqlModelGradeMapper:
    @staticmethod
    def to_model(entity: Grade) -> SqlModelGrade:
        return SqlModelGrade.model_validate(
            {
                "enrollment_id": entity.enrollment_id,
                "grade_component_id": entity.grade_component_id,
                "score": entity.score,
                "updated_by": entity.updated_by,
                "updated_at": entity.updated_at,
            }
        )

    @staticmethod
    def to_domain(record: SqlModelGrade) -> Grade:
        return Grade(
            enrollment_id=str(record.enrollment_id),
            grade_component_id=str(record.grade_component_id),
            score=record.score,
            updated_by=str(record.updated_by),
            updated_at=record.updated_at,
        )
