from uuid import UUID

from sqlalchemy import ColumnElement
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import Session, col, func, select

from app.modules.course_class.domain.entities.class_schedule import ClassSchedule
from app.modules.course_class.domain.repositories.class_schedule_repository import (
    ClassScheduleRepository,
)
from app.modules.course_class.infrastructure.persistence.mappers.sqlmodel_class_schedule_mapper import (
    SqlModelClassScheduleMapper,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_class_schedule import (
    SqlModelClassSchedule,
)
from app.shared.errors import StorageConflict


class SqlModelClassScheduleRepository(ClassScheduleRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, id: str) -> ClassSchedule | None:
        row = self.session.get(SqlModelClassSchedule, UUID(id))
        return SqlModelClassScheduleMapper.to_domain(row) if row is not None else None

    def list_page(
        self, page: int, limit: int, course_class_id: str | None = None
    ) -> list[ClassSchedule]:
        statement = select(SqlModelClassSchedule).where(*self._filters(course_class_id))
        statement = statement.order_by(col(SqlModelClassSchedule.id))
        statement = statement.offset((page - 1) * limit).limit(limit)
        return [
            SqlModelClassScheduleMapper.to_domain(row)
            for row in self.session.exec(statement)
        ]

    def count(self, course_class_id: str | None = None) -> int:
        return self.session.exec(
            select(func.count())
            .select_from(SqlModelClassSchedule)
            .where(*self._filters(course_class_id))
        ).one()

    @staticmethod
    def _filters(course_class_id: str | None) -> list[ColumnElement[bool]]:
        if course_class_id is None:
            return []
        return [col(SqlModelClassSchedule.course_class_id) == UUID(course_class_id)]

    def add(self, entity: ClassSchedule) -> ClassSchedule:
        row = SqlModelClassScheduleMapper.to_model(entity)
        self.session.add(row)
        self._commit()
        self.session.refresh(row)
        return SqlModelClassScheduleMapper.to_domain(row)

    def update(self, entity: ClassSchedule) -> ClassSchedule:
        source = SqlModelClassScheduleMapper.to_model(entity)
        row = self.session.get(SqlModelClassSchedule, source.id)
        if row is None:
            raise LookupError("ClassSchedule disappeared during update")
        for field in type(source).model_fields:
            if field not in ("id",):
                setattr(row, field, getattr(source, field))
        self._commit()
        self.session.refresh(row)
        return SqlModelClassScheduleMapper.to_domain(row)

    def remove(self, entity: ClassSchedule) -> None:
        source = SqlModelClassScheduleMapper.to_model(entity)
        row = self.session.get(SqlModelClassSchedule, source.id)
        if row is None:
            raise LookupError("ClassSchedule disappeared during deletion")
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
