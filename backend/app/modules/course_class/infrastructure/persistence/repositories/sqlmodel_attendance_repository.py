from uuid import UUID

from sqlalchemy import ColumnElement
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import Session, col, func, select

from app.modules.course_class.domain.entities.attendance import Attendance
from app.modules.course_class.domain.repositories.attendance_repository import (
    AttendanceRepository,
)
from app.modules.course_class.infrastructure.persistence.mappers.sqlmodel_attendance_mapper import (
    SqlModelAttendanceMapper,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_attendance import (
    SqlModelAttendance,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_class_session import (
    SqlModelClassSession,
)
from app.shared.errors import StorageConflict


class SqlModelAttendanceRepository(AttendanceRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_class_session_id_and_enrollment_id(
        self, class_session_id: str, enrollment_id: str
    ) -> Attendance | None:
        row = self.session.get(
            SqlModelAttendance, (UUID(class_session_id), UUID(enrollment_id))
        )
        return SqlModelAttendanceMapper.to_domain(row) if row is not None else None

    def list_page(
        self,
        page: int,
        limit: int,
        lecturer_id: str,
        class_session_id: str | None = None,
    ) -> list[Attendance]:
        statement = (
            select(SqlModelAttendance)
            .join(
                SqlModelClassSession,
                col(SqlModelAttendance.class_session_id)
                == col(SqlModelClassSession.id),
            )
            .where(*self._filters(lecturer_id, class_session_id))
        )
        statement = statement.order_by(col(SqlModelAttendance.class_session_id))
        statement = statement.order_by(col(SqlModelAttendance.enrollment_id))
        statement = statement.offset((page - 1) * limit).limit(limit)
        return [
            SqlModelAttendanceMapper.to_domain(row)
            for row in self.session.exec(statement)
        ]

    def count(self, lecturer_id: str, class_session_id: str | None = None) -> int:
        return self.session.exec(
            select(func.count())
            .select_from(SqlModelAttendance)
            .join(
                SqlModelClassSession,
                col(SqlModelAttendance.class_session_id)
                == col(SqlModelClassSession.id),
            )
            .where(*self._filters(lecturer_id, class_session_id))
        ).one()

    @staticmethod
    def _filters(
        lecturer_id: str, class_session_id: str | None
    ) -> list[ColumnElement[bool]]:
        filters = [col(SqlModelClassSession.lecturer_id) == UUID(lecturer_id)]
        if class_session_id is not None:
            filters.append(
                col(SqlModelAttendance.class_session_id) == UUID(class_session_id)
            )
        return filters

    def add(self, entity: Attendance) -> Attendance:
        row = SqlModelAttendanceMapper.to_model(entity)
        self.session.add(row)
        self._commit()
        self.session.refresh(row)
        return SqlModelAttendanceMapper.to_domain(row)

    def update(self, entity: Attendance) -> Attendance:
        source = SqlModelAttendanceMapper.to_model(entity)
        row = self.session.get(
            SqlModelAttendance, (source.class_session_id, source.enrollment_id)
        )
        if row is None:
            raise LookupError("Attendance disappeared during update")
        for field in type(source).model_fields:
            if field not in ("class_session_id", "enrollment_id"):
                setattr(row, field, getattr(source, field))
        self._commit()
        self.session.refresh(row)
        return SqlModelAttendanceMapper.to_domain(row)

    def _commit(self) -> None:
        try:
            self.session.commit()
        except IntegrityError as error:
            self.session.rollback()
            raise StorageConflict() from error
        except SQLAlchemyError:
            self.session.rollback()
            raise
