from uuid import UUID

from app.modules.auth.domain.entities import Student
from app.modules.auth.infrastructure.persistence.models import SqlModelStudent


class SqlModelStudentMapper:
    @staticmethod
    def to_persistence_id(user_id: str) -> UUID:
        return UUID(user_id)

    @staticmethod
    def to_model(student: Student) -> SqlModelStudent:
        return SqlModelStudent.model_validate(
            {
                "user_id": student.user_id,
                "curriculum_id": student.curriculum_id,
                "student_code": student.student_code,
                "enrollment_date": student.enrollment_date,
                "status": student.student_status,
            }
        )

    @staticmethod
    def to_domain(student: SqlModelStudent) -> Student:
        return Student(
            user_id=str(student.user_id),
            curriculum_id=str(student.curriculum_id),
            student_code=student.student_code,
            enrollment_date=student.enrollment_date,
            student_status=student.status,
        )
