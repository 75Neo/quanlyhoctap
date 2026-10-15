from app.modules.auth.domain import Lecturer
from app.modules.auth.infrastructure.entities import SqlModelLecturer


class SqlModelLecturerMapper:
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
