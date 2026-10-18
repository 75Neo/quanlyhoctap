from collections.abc import Callable
from uuid import UUID

from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import Session, col, func, select

from app.modules.course_class.domain.entities.course_class import CourseClass
from app.modules.course_class.domain.repositories.course_class_repository import (
    CourseClassRepository,
)
from app.modules.course_class.infrastructure.persistence.mappers.sqlmodel_course_class_mapper import (
    SqlModelCourseClassMapper,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_course_class import (
    SqlModelCourseClass,
)
from app.shared.resource_errors import StorageConflict


class SqlModelCourseClassRepository(CourseClassRepository):
    def __init__(
        self,
        session: Session,
        stage_defaults: Callable[[Session, UUID], None] | None = None,
        remove_components: Callable[[Session, UUID], None] | None = None,
    ) -> None:
        self.session = session
        self.stage_defaults = stage_defaults
        self.remove_components = remove_components

    def get_by_id(self, id: str) -> CourseClass | None:
        row = self.session.get(SqlModelCourseClass, UUID(id))
        return SqlModelCourseClassMapper.to_domain(row) if row is not None else None

    def list_page(self, page: int, limit: int) -> list[CourseClass]:
        statement = select(SqlModelCourseClass)
        statement = statement.order_by(col(SqlModelCourseClass.id))
        statement = statement.offset((page - 1) * limit).limit(limit)
        return [
            SqlModelCourseClassMapper.to_domain(row)
            for row in self.session.exec(statement)
        ]

    def count(self) -> int:
        return self.session.exec(
            select(func.count()).select_from(SqlModelCourseClass)
        ).one()

    def add(self, entity: CourseClass) -> CourseClass:
        row = SqlModelCourseClassMapper.to_model(entity)
        self.session.add(row)
        if self.stage_defaults is not None:
            self.stage_defaults(self.session, row.id)
        self._commit()
        self.session.refresh(row)
        return SqlModelCourseClassMapper.to_domain(row)

    def update(self, entity: CourseClass) -> CourseClass:
        source = SqlModelCourseClassMapper.to_model(entity)
        row = self.session.get(SqlModelCourseClass, source.id)
        if row is None:
            raise LookupError("CourseClass disappeared during update")
        for field in type(source).model_fields:
            if field not in ("id",):
                setattr(row, field, getattr(source, field))
        self._commit()
        self.session.refresh(row)
        return SqlModelCourseClassMapper.to_domain(row)

    def remove(self, entity: CourseClass) -> None:
        source = SqlModelCourseClassMapper.to_model(entity)
        row = self.session.get(SqlModelCourseClass, source.id)
        if row is None:
            raise LookupError("CourseClass disappeared during deletion")
        if self.remove_components is not None:
            self.remove_components(self.session, row.id)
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
