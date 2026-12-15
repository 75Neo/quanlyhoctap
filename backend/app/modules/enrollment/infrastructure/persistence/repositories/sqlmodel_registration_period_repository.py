from uuid import UUID

from sqlalchemy import ColumnElement
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import Session, col, func, select

from app.modules.enrollment.domain.entities.registration_period import (
    RegistrationPeriod,
)
from app.modules.enrollment.domain.repositories.registration_period_repository import (
    RegistrationPeriodRepository,
)
from app.modules.enrollment.domain.types import RegistrationPeriodStatus
from app.modules.enrollment.infrastructure.persistence.mappers.sqlmodel_registration_period_mapper import (
    SqlModelRegistrationPeriodMapper,
)
from app.modules.enrollment.infrastructure.persistence.models.sqlmodel_registration_period import (
    SqlModelRegistrationPeriod,
)
from app.shared.errors import StorageConflict


class SqlModelRegistrationPeriodRepository(RegistrationPeriodRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, id: str) -> RegistrationPeriod | None:
        row = self.session.get(SqlModelRegistrationPeriod, UUID(id))
        return (
            SqlModelRegistrationPeriodMapper.to_domain(row) if row is not None else None
        )

    @staticmethod
    def _filters(
        semester_id: str | None,
        status: RegistrationPeriodStatus | None,
        search: str | None,
    ) -> list[ColumnElement[bool]]:
        conditions: list[ColumnElement[bool]] = []
        if semester_id is not None:
            conditions.append(
                col(SqlModelRegistrationPeriod.semester_id) == UUID(semester_id)
            )
        if status is not None:
            conditions.append(col(SqlModelRegistrationPeriod.status) == status)
        if search and (term := search.strip()):
            conditions.append(
                col(SqlModelRegistrationPeriod.name).icontains(term, autoescape=True)
            )
        return conditions

    def list_page(
        self,
        page: int,
        limit: int,
        semester_id: str | None = None,
        status: RegistrationPeriodStatus | None = None,
        search: str | None = None,
    ) -> list[RegistrationPeriod]:
        statement = select(SqlModelRegistrationPeriod).where(
            *self._filters(semester_id, status, search)
        )
        statement = statement.order_by(col(SqlModelRegistrationPeriod.id))
        statement = statement.offset((page - 1) * limit).limit(limit)
        return [
            SqlModelRegistrationPeriodMapper.to_domain(row)
            for row in self.session.exec(statement)
        ]

    def count(
        self,
        semester_id: str | None = None,
        status: RegistrationPeriodStatus | None = None,
        search: str | None = None,
    ) -> int:
        return self.session.exec(
            select(func.count())
            .select_from(SqlModelRegistrationPeriod)
            .where(*self._filters(semester_id, status, search))
        ).one()

    def add(self, entity: RegistrationPeriod) -> RegistrationPeriod:
        row = SqlModelRegistrationPeriodMapper.to_model(entity)
        self.session.add(row)
        self._commit()
        self.session.refresh(row)
        return SqlModelRegistrationPeriodMapper.to_domain(row)

    def update(self, entity: RegistrationPeriod) -> RegistrationPeriod:
        source = SqlModelRegistrationPeriodMapper.to_model(entity)
        row = self.session.get(SqlModelRegistrationPeriod, source.id)
        if row is None:
            raise LookupError("RegistrationPeriod disappeared during update")
        for field in type(source).model_fields:
            if field not in ("id",):
                setattr(row, field, getattr(source, field))
        self._commit()
        self.session.refresh(row)
        return SqlModelRegistrationPeriodMapper.to_domain(row)

    def remove(self, entity: RegistrationPeriod) -> None:
        source = SqlModelRegistrationPeriodMapper.to_model(entity)
        row = self.session.get(SqlModelRegistrationPeriod, source.id)
        if row is None:
            raise LookupError("RegistrationPeriod disappeared during deletion")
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
