from app.modules.course_class.domain.entities.attendance import Attendance
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_attendance import (
    SqlModelAttendance,
)


class SqlModelAttendanceMapper:
    @staticmethod
    def to_model(entity: Attendance) -> SqlModelAttendance:
        return SqlModelAttendance.model_validate(
            {
                "class_session_id": entity.class_session_id,
                "enrollment_id": entity.enrollment_id,
                "status": entity.status,
                "note": entity.note,
                "marked_by": entity.marked_by,
                "marked_at": entity.marked_at,
                "updated_at": entity.updated_at,
            }
        )

    @staticmethod
    def to_domain(record: SqlModelAttendance) -> Attendance:
        return Attendance(
            class_session_id=str(record.class_session_id),
            enrollment_id=str(record.enrollment_id),
            status=record.status,
            note=record.note,
            marked_by=str(record.marked_by),
            marked_at=record.marked_at,
            updated_at=record.updated_at,
        )
