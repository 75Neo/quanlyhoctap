from uuid import UUID

from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.sql.elements import ColumnElement
from sqlmodel import Session, col, func, select

from app.modules.auth.domain.entities import Lecturer
from app.modules.auth.domain.repositories.profile_repositories import (
    LecturerProfileRepository,
)
from app.modules.auth.domain.types import LecturerStatus
from app.modules.auth.infrastructure.persistence.mappers.sqlmodel_lecturer_mapper import (
    SqlModelLecturerMapper,
)
from app.modules.auth.infrastructure.persistence.models.sqlmodel_lecturer import (
    SqlModelLecturer,
)
from app.modules.auth.infrastructure.persistence.models.sqlmodel_user import (
    SqlModelUser,
)
from app.shared.errors import StorageConflict


class SqlModelLecturerProfileRepository(LecturerProfileRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_user_id(self, user_id: str) -> Lecturer | None:
        row = self.session.get(SqlModelLecturer, UUID(user_id))
        return SqlModelLecturerMapper.to_domain(row) if row is not None else None

    @staticmethod
    def _filters(
        search: str | None, status: LecturerStatus | None, search_accounts: bool
    ) -> list[ColumnElement[bool]]:
        conditions: list[ColumnElement[bool]] = []
        if search and (term := search.strip()):
            match = col(SqlModelLecturer.lecturer_code).icontains(term, autoescape=True)
            if search_accounts:
                accounts = select(col(SqlModelUser.id)).where(
                    or_(
                        col(SqlModelUser.full_name).icontains(term, autoescape=True),
                        col(SqlModelUser.email).icontains(term, autoescape=True),
                    )
                )
                match = or_(match, col(SqlModelLecturer.user_id).in_(accounts))
            conditions.append(match)
        if status is not None:
            conditions.append(col(SqlModelLecturer.status) == status)
        return conditions

    def list_page(
        self,
        page: int,
        limit: int,
        *,
        search: str | None = None,
        status: LecturerStatus | None = None,
        search_accounts: bool = False,
    ) -> list[Lecturer]:
        statement = select(SqlModelLecturer).where(
            *self._filters(search, status, search_accounts)
        )
        statement = statement.order_by(col(SqlModelLecturer.user_id))
        statement = statement.offset((page - 1) * limit).limit(limit)
        return [
            SqlModelLecturerMapper.to_domain(row)
            for row in self.session.exec(statement)
        ]

    def count(
        self,
        *,
        search: str | None = None,
        status: LecturerStatus | None = None,
        search_accounts: bool = False,
    ) -> int:
        statement = (
            select(func.count())
            .select_from(SqlModelLecturer)
            .where(*self._filters(search, status, search_accounts))
        )
        return self.session.exec(statement).one()

    def add(self, entity: Lecturer) -> Lecturer:
        row = SqlModelLecturerMapper.to_model(entity)
        self.session.add(row)
        self._commit()
        self.session.refresh(row)
        return SqlModelLecturerMapper.to_domain(row)

    def update(self, entity: Lecturer) -> Lecturer:
        source = SqlModelLecturerMapper.to_model(entity)
        row = self.session.get(SqlModelLecturer, source.user_id)
        if row is None:
            raise LookupError("Lecturer disappeared during update")
        for field in type(source).model_fields:
            if field not in ("user_id",):
                setattr(row, field, getattr(source, field))
        self._commit()
        self.session.refresh(row)
        return SqlModelLecturerMapper.to_domain(row)

    def remove(self, entity: Lecturer) -> None:
        source = SqlModelLecturerMapper.to_model(entity)
        row = self.session.get(SqlModelLecturer, source.user_id)
        if row is None:
            raise LookupError("Lecturer disappeared during deletion")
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
