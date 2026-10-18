from app.modules.course_class.domain.entities.teaching_assignment import (
    TeachingAssignment,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_teaching_assignment import (
    SqlModelTeachingAssignment,
)


class SqlModelTeachingAssignmentMapper:
    @staticmethod
    def to_model(entity: TeachingAssignment) -> SqlModelTeachingAssignment:
        return SqlModelTeachingAssignment.model_validate(
            {
                "course_class_id": entity.course_class_id,
                "lecturer_id": entity.lecturer_id,
                "assigned_at": entity.assigned_at,
            }
        )

    @staticmethod
    def to_domain(record: SqlModelTeachingAssignment) -> TeachingAssignment:
        return TeachingAssignment(
            course_class_id=str(record.course_class_id),
            lecturer_id=str(record.lecturer_id),
            assigned_at=record.assigned_at,
        )
