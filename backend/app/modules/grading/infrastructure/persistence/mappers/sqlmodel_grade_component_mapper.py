from app.modules.grading.domain.entities.grade_component import GradeComponent
from app.modules.grading.infrastructure.persistence.models.sqlmodel_grade_component import (
    SqlModelGradeComponent,
)


class SqlModelGradeComponentMapper:
    @staticmethod
    def to_model(entity: GradeComponent) -> SqlModelGradeComponent:
        return SqlModelGradeComponent.model_validate(
            {
                "id": entity.id,
                "course_class_id": entity.course_class_id,
                "name": entity.name,
                "weight": entity.weight,
                "max_score": entity.max_score,
                "display_order": entity.display_order,
            }
        )

    @staticmethod
    def to_domain(record: SqlModelGradeComponent) -> GradeComponent:
        return GradeComponent(
            id=str(record.id),
            course_class_id=str(record.course_class_id),
            name=record.name,
            weight=record.weight,
            max_score=record.max_score,
            display_order=record.display_order,
        )
