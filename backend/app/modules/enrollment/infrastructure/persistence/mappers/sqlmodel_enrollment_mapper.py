from app.modules.enrollment.domain.entities.enrollment import Enrollment
from app.modules.enrollment.infrastructure.persistence.models.sqlmodel_enrollment import (
    SqlModelEnrollment,
)


class SqlModelEnrollmentMapper:
    @staticmethod
    def to_model(entity: Enrollment) -> SqlModelEnrollment:
        return SqlModelEnrollment.model_validate(
            {
                "id": entity.id,
                "student_id": entity.student_id,
                "course_class_id": entity.course_class_id,
                "registration_period_id": entity.registration_period_id,
                "status": entity.status,
                "registered_at": entity.registered_at,
                "cancelled_at": entity.cancelled_at,
                "final_score": entity.final_score,
                "letter_grade": entity.letter_grade,
                "result": entity.result,
            }
        )

    @staticmethod
    def to_domain(record: SqlModelEnrollment) -> Enrollment:
        return Enrollment(
            id=str(record.id),
            student_id=str(record.student_id),
            course_class_id=str(record.course_class_id),
            registration_period_id=str(record.registration_period_id),
            status=record.status,
            registered_at=record.registered_at,
            cancelled_at=record.cancelled_at,
            final_score=record.final_score,
            letter_grade=record.letter_grade,
            result=record.result,
        )
