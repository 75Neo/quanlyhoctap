from uuid import UUID

from sqlalchemy import ColumnElement
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import Session, col, func, select

from app.modules.course_class.domain.entities.class_session import ClassSession
from app.modules.course_class.domain.repositories.class_session_repository import (
    ClassSessionRepository,
)
from app.modules.course_class.infrastructure.persistence.mappers.sqlmodel_class_session_mapper import (
    SqlModelClassSessionMapper,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_class_session import (
    SqlModelClassSession,
)
from app.shared.errors import StorageConflict


class SqlModelClassSessionRepository(ClassSessionRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, id: str) -> ClassSession | None:
        row = self.session.get(SqlModelClassSession, UUID(id))
        return SqlModelClassSessionMapper.to_domain(row) if row is not None else None

    def list_page(
        self, page: int, limit: int, course_class_id: str | None = None
    ) -> list[ClassSession]:
        statement = select(SqlModelClassSession).where(*self._filters(course_class_id))
        statement = statement.order_by(col(SqlModelClassSession.id))
        statement = statement.offset((page - 1) * limit).limit(limit)
        return [
            SqlModelClassSessionMapper.to_domain(row)
            for row in self.session.exec(statement)
        ]

    def count(self, course_class_id: str | None = None) -> int:
        return self.session.exec(
            select(func.count())
            .select_from(SqlModelClassSession)
            .where(*self._filters(course_class_id))
        ).one()

    @staticmethod
    def _filters(course_class_id: str | None) -> list[ColumnElement[bool]]:
        if course_class_id is None:
            return []
        return [col(SqlModelClassSession.course_class_id) == UUID(course_class_id)]

    def add(self, entity: ClassSession) -> ClassSession:
        row = SqlModelClassSessionMapper.to_model(entity)
        self.session.add(row)
        self._commit()
        self.session.refresh(row)
        return SqlModelClassSessionMapper.to_domain(row)

    def update(self, entity: ClassSession) -> ClassSession:
        source = SqlModelClassSessionMapper.to_model(entity)
        row = self.session.get(SqlModelClassSession, source.id)
        if row is None:
            raise LookupError("ClassSession disappeared during update")
        for field in type(source).model_fields:
            if field not in ("id",):
                setattr(row, field, getattr(source, field))
        self._commit()
        self.session.refresh(row)
        return SqlModelClassSessionMapper.to_domain(row)

    def remove(self, entity: ClassSession) -> None:
        source = SqlModelClassSessionMapper.to_model(entity)
        row = self.session.get(SqlModelClassSession, source.id)
        if row is None:
            raise LookupError("ClassSession disappeared during deletion")
        self.session.delete(row)
        self._commit()

    def _commit(self) -> None:
        try:
            self.session.commit()
        except IntegrityError as error:
            self.session.rollback()
            raise StorageConflict() from error
        except SQLAlchemyError:
            self.session.rollback()
            raise
