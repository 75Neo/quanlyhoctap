from uuid import UUID

from sqlalchemy import ColumnElement
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import Session, col, func, select

from app.modules.course_class.domain.entities.exam_schedule import ExamSchedule
from app.modules.course_class.domain.repositories.exam_schedule_repository import (
    ExamScheduleRepository,
)
from app.modules.course_class.infrastructure.persistence.mappers.sqlmodel_exam_schedule_mapper import (
    SqlModelExamScheduleMapper,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_exam_schedule import (
    SqlModelExamSchedule,
)
from app.shared.errors import StorageConflict


class SqlModelExamScheduleRepository(ExamScheduleRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, id: str) -> ExamSchedule | None:
        row = self.session.get(SqlModelExamSchedule, UUID(id))
        return SqlModelExamScheduleMapper.to_domain(row) if row is not None else None

    def list_page(
        self, page: int, limit: int, course_class_id: str | None = None
    ) -> list[ExamSchedule]:
        statement = select(SqlModelExamSchedule).where(*self._filters(course_class_id))
        statement = statement.order_by(col(SqlModelExamSchedule.id))
        statement = statement.offset((page - 1) * limit).limit(limit)
        return [
            SqlModelExamScheduleMapper.to_domain(row)
            for row in self.session.exec(statement)
        ]

    def count(self, course_class_id: str | None = None) -> int:
        return self.session.exec(
            select(func.count())
            .select_from(SqlModelExamSchedule)
            .where(*self._filters(course_class_id))
        ).one()

    @staticmethod
    def _filters(course_class_id: str | None) -> list[ColumnElement[bool]]:
        if course_class_id is None:
            return []
        return [col(SqlModelExamSchedule.course_class_id) == UUID(course_class_id)]

    def add(self, entity: ExamSchedule) -> ExamSchedule:
        row = SqlModelExamScheduleMapper.to_model(entity)
        self.session.add(row)
        self._commit()
        self.session.refresh(row)
        return SqlModelExamScheduleMapper.to_domain(row)

    def update(self, entity: ExamSchedule) -> ExamSchedule:
        source = SqlModelExamScheduleMapper.to_model(entity)
        row = self.session.get(SqlModelExamSchedule, source.id)
        if row is None:
            raise LookupError("ExamSchedule disappeared during update")
        for field in type(source).model_fields:
            if field not in ("id",):
                setattr(row, field, getattr(source, field))
        self._commit()
        self.session.refresh(row)
        return SqlModelExamScheduleMapper.to_domain(row)

    def remove(self, entity: ExamSchedule) -> None:
        source = SqlModelExamScheduleMapper.to_model(entity)
        row = self.session.get(SqlModelExamSchedule, source.id)
        if row is None:
            raise LookupError("ExamSchedule disappeared during deletion")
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
