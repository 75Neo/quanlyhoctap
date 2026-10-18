from uuid import UUID

from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import Session, col, func, select

from app.modules.grading.domain.entities.grade_component import GradeComponent
from app.modules.grading.domain.repositories.grade_component_repository import (
    GradeComponentRepository,
)
from app.modules.grading.infrastructure.persistence.mappers.sqlmodel_grade_component_mapper import (
    SqlModelGradeComponentMapper,
)
from app.modules.grading.infrastructure.persistence.models.sqlmodel_grade_component import (
    SqlModelGradeComponent,
)
from app.shared.resource_errors import StorageConflict


class SqlModelGradeComponentRepository(GradeComponentRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, id: str) -> GradeComponent | None:
        row = self.session.get(SqlModelGradeComponent, UUID(id))
        return SqlModelGradeComponentMapper.to_domain(row) if row is not None else None

    def list_page(
        self, page: int, limit: int, course_class_id: str | None = None
    ) -> list[GradeComponent]:
        statement = select(SqlModelGradeComponent)
        if course_class_id is not None:
            statement = statement.where(
                col(SqlModelGradeComponent.course_class_id) == UUID(course_class_id)
            )
        statement = statement.order_by(
            col(SqlModelGradeComponent.course_class_id),
            col(SqlModelGradeComponent.display_order),
            col(SqlModelGradeComponent.id),
        )
        statement = statement.offset((page - 1) * limit).limit(limit)
        return [
            SqlModelGradeComponentMapper.to_domain(row)
            for row in self.session.exec(statement)
        ]

    def count(self, course_class_id: str | None = None) -> int:
        statement = select(func.count()).select_from(SqlModelGradeComponent)
        if course_class_id is not None:
            statement = statement.where(
                col(SqlModelGradeComponent.course_class_id) == UUID(course_class_id)
            )
        return self.session.exec(statement).one()

    def add(self, entity: GradeComponent) -> GradeComponent:
        row = SqlModelGradeComponentMapper.to_model(entity)
        self.session.add(row)
        self._commit()
        self.session.refresh(row)
        return SqlModelGradeComponentMapper.to_domain(row)

    def update(self, entity: GradeComponent) -> GradeComponent:
        source = SqlModelGradeComponentMapper.to_model(entity)
        row = self.session.get(SqlModelGradeComponent, source.id)
        if row is None:
            raise LookupError("GradeComponent disappeared during update")
        for field in type(source).model_fields:
            if field not in ("id",):
                setattr(row, field, getattr(source, field))
        self._commit()
        self.session.refresh(row)
        return SqlModelGradeComponentMapper.to_domain(row)

    def remove(self, entity: GradeComponent) -> None:
        source = SqlModelGradeComponentMapper.to_model(entity)
        row = self.session.get(SqlModelGradeComponent, source.id)
        if row is None:
            raise LookupError("GradeComponent disappeared during deletion")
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
