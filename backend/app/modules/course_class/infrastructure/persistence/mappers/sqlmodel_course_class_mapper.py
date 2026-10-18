from app.modules.course_class.domain.entities.course_class import CourseClass
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_course_class import (
    SqlModelCourseClass,
)


class SqlModelCourseClassMapper:
    @staticmethod
    def to_model(entity: CourseClass) -> SqlModelCourseClass:
        return SqlModelCourseClass.model_validate(
            {
                "id": entity.id,
                "course_id": entity.course_id,
                "semester_id": entity.semester_id,
                "class_code": entity.class_code,
                "capacity": entity.capacity,
                "status": entity.status,
                "grading_status": entity.grading_status,
                "finalized_by": entity.finalized_by,
                "finalized_at": entity.finalized_at,
                "created_at": entity.created_at,
                "updated_at": entity.updated_at,
            }
        )

    @staticmethod
    def to_domain(record: SqlModelCourseClass) -> CourseClass:
        return CourseClass(
            id=str(record.id),
            course_id=str(record.course_id),
            semester_id=str(record.semester_id),
            class_code=record.class_code,
            capacity=record.capacity,
            status=record.status,
            grading_status=record.grading_status,
            finalized_by=str(record.finalized_by)
            if record.finalized_by is not None
            else None,
            finalized_at=record.finalized_at,
            created_at=record.created_at,
            updated_at=record.updated_at,
        )
