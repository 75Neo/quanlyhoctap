from sqlalchemy.exc import SQLAlchemyError
from sqlmodel import Session, col, select

from app.modules.auth.domain.entities import Lecturer
from app.modules.auth.domain.repositories import LecturerRepository
from app.modules.auth.infrastructure.persistence.mappers import SqlModelLecturerMapper
from app.modules.auth.infrastructure.persistence.models import SqlModelLecturer


class SqlModelLecturerRepository(LecturerRepository):
    """Lecturer profile persistence with 1-based pagination and committed writes."""

    def __init__(self, session: Session):
        self.session = session

    def get_lecturers(self, page: int, limit: int) -> list[Lecturer]:
        if page < 1 or limit < 1:
            raise ValueError("page and limit must be greater than zero")

        statement = (
            select(SqlModelLecturer)
            .order_by(
                col(SqlModelLecturer.lecturer_code), col(SqlModelLecturer.user_id)
            )
            .offset((page - 1) * limit)
            .limit(limit)
        )
        return [
            SqlModelLecturerMapper.to_domain(lecturer)
            for lecturer in self.session.exec(statement)
        ]

    def add_lecturer(self, lecturer: Lecturer) -> Lecturer:
        record = SqlModelLecturerMapper.to_model(lecturer)
        self.session.add(record)
        self._commit()
        self.session.refresh(record)
        return SqlModelLecturerMapper.to_domain(record)

    def remove_lecturer(self, lecturer: Lecturer) -> Lecturer:
        record = self._get_record(lecturer.user_id)
        removed = SqlModelLecturerMapper.to_domain(record)
        self.session.delete(record)
        self._commit()
        return removed

    def get_lecturer(self, user_id: str) -> Lecturer:
        return SqlModelLecturerMapper.to_domain(self._get_record(user_id))

    def update_lecturer(self, lecturer: Lecturer) -> Lecturer:
        record = self._get_record(lecturer.user_id)
        updated = SqlModelLecturerMapper.to_model(lecturer)
        for field in updated.model_fields:
            setattr(record, field, getattr(updated, field))
        self._commit()
        self.session.refresh(record)
        return SqlModelLecturerMapper.to_domain(record)

    def _get_record(self, user_id: str) -> SqlModelLecturer:
        record = self.session.get(
            SqlModelLecturer, SqlModelLecturerMapper.to_persistence_id(user_id)
        )
        if record is None:
            raise LookupError(f"Lecturer {user_id} not found")
        return record

    def _commit(self) -> None:
        try:
            self.session.commit()
        except SQLAlchemyError:
            self.session.rollback()
            raise
