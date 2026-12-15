from sqlalchemy import String, cast, or_
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.sql.elements import ColumnElement
from sqlmodel import Session, col, func, select

from app.modules.course_class.domain.entities.lesson_period import LessonPeriod
from app.modules.course_class.domain.repositories.lesson_period_repository import (
    LessonPeriodRepository,
)
from app.modules.course_class.infrastructure.persistence.mappers.sqlmodel_lesson_period_mapper import (
    SqlModelLessonPeriodMapper,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_lesson_period import (
    SqlModelLessonPeriod,
)
from app.shared.errors import StorageConflict


class SqlModelLessonPeriodRepository(LessonPeriodRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_period_no(self, period_no: str) -> LessonPeriod | None:
        row = self.session.get(SqlModelLessonPeriod, int(period_no))
        return SqlModelLessonPeriodMapper.to_domain(row) if row is not None else None

    @staticmethod
    def _filters(search: str | None) -> list[ColumnElement[bool]]:
        if not (search := (search or "").strip()):
            return []

        start_time = func.substr(
            cast(col(SqlModelLessonPeriod.start_time), String), 1, 5
        )
        end_time = func.substr(cast(col(SqlModelLessonPeriod.end_time), String), 1, 5)
        return [
            or_(
                col(SqlModelLessonPeriod.name).icontains(search, autoescape=True),
                start_time.icontains(search, autoescape=True),
                end_time.icontains(search, autoescape=True),
            )
        ]

    def list_page(
        self, page: int, limit: int, *, search: str | None = None
    ) -> list[LessonPeriod]:
        statement = select(SqlModelLessonPeriod).where(*self._filters(search))
        statement = statement.order_by(col(SqlModelLessonPeriod.period_no))
        statement = statement.offset((page - 1) * limit).limit(limit)
        return [
            SqlModelLessonPeriodMapper.to_domain(row)
            for row in self.session.exec(statement)
        ]

    def count(self, *, search: str | None = None) -> int:
        return self.session.exec(
            select(func.count())
            .select_from(SqlModelLessonPeriod)
            .where(*self._filters(search))
        ).one()

    def add(self, entity: LessonPeriod) -> LessonPeriod:
        row = SqlModelLessonPeriodMapper.to_model(entity)
        self.session.add(row)
        self._commit()
        self.session.refresh(row)
        return SqlModelLessonPeriodMapper.to_domain(row)

    def update(self, entity: LessonPeriod) -> LessonPeriod:
        source = SqlModelLessonPeriodMapper.to_model(entity)
        row = self.session.get(SqlModelLessonPeriod, source.period_no)
        if row is None:
            raise LookupError("LessonPeriod disappeared during update")
        for field in type(source).model_fields:
            if field not in ("period_no",):
                setattr(row, field, getattr(source, field))
        self._commit()
        self.session.refresh(row)
        return SqlModelLessonPeriodMapper.to_domain(row)

    def remove(self, entity: LessonPeriod) -> None:
        source = SqlModelLessonPeriodMapper.to_model(entity)
        row = self.session.get(SqlModelLessonPeriod, source.period_no)
        if row is None:
            raise LookupError("LessonPeriod disappeared during deletion")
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
