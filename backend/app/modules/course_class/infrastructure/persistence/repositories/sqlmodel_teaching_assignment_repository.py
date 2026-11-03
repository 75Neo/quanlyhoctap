from uuid import UUID

from sqlalchemy import ColumnElement
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import Session, col, func, select

from app.modules.course_class.domain.entities.teaching_assignment import (
    TeachingAssignment,
)
from app.modules.course_class.domain.repositories.teaching_assignment_repository import (
    TeachingAssignmentRepository,
)
from app.modules.course_class.infrastructure.persistence.mappers.sqlmodel_teaching_assignment_mapper import (
    SqlModelTeachingAssignmentMapper,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_teaching_assignment import (
    SqlModelTeachingAssignment,
)
from app.shared.errors import StorageConflict


class SqlModelTeachingAssignmentRepository(TeachingAssignmentRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_course_class_id_and_lecturer_id(
        self, course_class_id: str, lecturer_id: str
    ) -> TeachingAssignment | None:
        row = self.session.get(
            SqlModelTeachingAssignment, (UUID(course_class_id), UUID(lecturer_id))
        )
        return (
            SqlModelTeachingAssignmentMapper.to_domain(row) if row is not None else None
        )

    def list_page(
        self,
        page: int,
        limit: int,
        course_class_id: str | None = None,
        lecturer_id: str | None = None,
    ) -> list[TeachingAssignment]:
        statement = select(SqlModelTeachingAssignment).where(
            *self._filters(course_class_id, lecturer_id)
        )
        statement = statement.order_by(col(SqlModelTeachingAssignment.course_class_id))
        statement = statement.order_by(col(SqlModelTeachingAssignment.lecturer_id))
        statement = statement.offset((page - 1) * limit).limit(limit)
        return [
            SqlModelTeachingAssignmentMapper.to_domain(row)
            for row in self.session.exec(statement)
        ]

    def count(
        self, course_class_id: str | None = None, lecturer_id: str | None = None
    ) -> int:
        return self.session.exec(
            select(func.count())
            .select_from(SqlModelTeachingAssignment)
            .where(*self._filters(course_class_id, lecturer_id))
        ).one()

    @staticmethod
    def _filters(
        course_class_id: str | None, lecturer_id: str | None
    ) -> list[ColumnElement[bool]]:
        filters: list[ColumnElement[bool]] = []
        if course_class_id is not None:
            filters.append(col(SqlModelTeachingAssignment.course_class_id) == UUID(course_class_id))
        if lecturer_id is not None:
            filters.append(col(SqlModelTeachingAssignment.lecturer_id) == UUID(lecturer_id))
        return filters

    def add(self, entity: TeachingAssignment) -> TeachingAssignment:
        row = SqlModelTeachingAssignmentMapper.to_model(entity)
        self.session.add(row)
        self._commit()
        self.session.refresh(row)
        return SqlModelTeachingAssignmentMapper.to_domain(row)

    def update(self, entity: TeachingAssignment) -> TeachingAssignment:
        source = SqlModelTeachingAssignmentMapper.to_model(entity)
        row = self.session.get(
            SqlModelTeachingAssignment, (source.course_class_id, source.lecturer_id)
        )
        if row is None:
            raise LookupError("TeachingAssignment disappeared during update")
        for field in type(source).model_fields:
            if field not in ("course_class_id", "lecturer_id"):
                setattr(row, field, getattr(source, field))
        self._commit()
        self.session.refresh(row)
        return SqlModelTeachingAssignmentMapper.to_domain(row)

    def remove(self, entity: TeachingAssignment) -> None:
        source = SqlModelTeachingAssignmentMapper.to_model(entity)
        row = self.session.get(
            SqlModelTeachingAssignment, (source.course_class_id, source.lecturer_id)
        )
        if row is None:
            raise LookupError("TeachingAssignment disappeared during deletion")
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
