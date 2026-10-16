from uuid import UUID

from app.modules.auth.domain.entities import Lecturer
from app.modules.auth.infrastructure.persistence.models import SqlModelLecturer


class SqlModelLecturerMapper:
    @staticmethod
    def to_persistence_id(user_id: str) -> UUID:
        return UUID(user_id)

    @staticmethod
    def to_model(lecturer: Lecturer) -> SqlModelLecturer:
        return SqlModelLecturer.model_validate(
            {
                "user_id": lecturer.user_id,
                "lecturer_code": lecturer.lecturer_code,
                "academic_title": lecturer.academic_title,
                "status": lecturer.lecturer_status,
            }
        )

    @staticmethod
    def to_domain(lecturer: SqlModelLecturer) -> Lecturer:
        return Lecturer(
            user_id=str(lecturer.user_id),
            lecturer_code=lecturer.lecturer_code,
            academic_title=lecturer.academic_title,
            lecturer_status=lecturer.status,
        )
