from uuid import UUID

from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.sql.elements import ColumnElement
from sqlmodel import Session, col, func, select

from app.modules.auth.domain.entities import Student
from app.modules.auth.domain.repositories.profile_repositories import (
    StudentProfileRepository,
)
from app.modules.auth.domain.types import StudentStatus
from app.modules.auth.infrastructure.persistence.mappers.sqlmodel_student_mapper import (
    SqlModelStudentMapper,
)
from app.modules.auth.infrastructure.persistence.models.sqlmodel_student import (
    SqlModelStudent,
)
from app.modules.auth.infrastructure.persistence.models.sqlmodel_user import (
    SqlModelUser,
)
from app.shared.errors import StorageConflict


class SqlModelStudentProfileRepository(StudentProfileRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_user_id(self, user_id: str) -> Student | None:
        row = self.session.get(SqlModelStudent, UUID(user_id))
        return SqlModelStudentMapper.to_domain(row) if row is not None else None

    @staticmethod
    def _filters(
        search: str | None, status: StudentStatus | None, search_accounts: bool
    ) -> list[ColumnElement[bool]]:
        conditions: list[ColumnElement[bool]] = []
        if search and (term := search.strip()):
            match = col(SqlModelStudent.student_code).icontains(term, autoescape=True)
            if search_accounts:
                accounts = select(col(SqlModelUser.id)).where(
                    or_(
                        col(SqlModelUser.full_name).icontains(term, autoescape=True),
                        col(SqlModelUser.email).icontains(term, autoescape=True),
                    )
                )
                match = or_(match, col(SqlModelStudent.user_id).in_(accounts))
            conditions.append(match)
        if status is not None:
            conditions.append(col(SqlModelStudent.status) == status)
        return conditions

    def list_page(
        self,
        page: int,
        limit: int,
        *,
        search: str | None = None,
        status: StudentStatus | None = None,
        search_accounts: bool = False,
    ) -> list[Student]:
        statement = select(SqlModelStudent).where(
            *self._filters(search, status, search_accounts)
        )
        statement = statement.order_by(col(SqlModelStudent.user_id))
        statement = statement.offset((page - 1) * limit).limit(limit)
        return [
            SqlModelStudentMapper.to_domain(row) for row in self.session.exec(statement)
        ]

    def count(
        self,
        *,
        search: str | None = None,
        status: StudentStatus | None = None,
        search_accounts: bool = False,
    ) -> int:
        statement = (
            select(func.count())
            .select_from(SqlModelStudent)
            .where(*self._filters(search, status, search_accounts))
        )
        return self.session.exec(statement).one()

    def add(self, entity: Student) -> Student:
        row = SqlModelStudentMapper.to_model(entity)
        self.session.add(row)
        self._commit()
        self.session.refresh(row)
        return SqlModelStudentMapper.to_domain(row)

    def update(self, entity: Student) -> Student:
        source = SqlModelStudentMapper.to_model(entity)
        row = self.session.get(SqlModelStudent, source.user_id)
        if row is None:
            raise LookupError("Student disappeared during update")
        for field in type(source).model_fields:
            if field not in ("user_id",):
                setattr(row, field, getattr(source, field))
        self._commit()
        self.session.refresh(row)
        return SqlModelStudentMapper.to_domain(row)

    def remove(self, entity: Student) -> None:
        source = SqlModelStudentMapper.to_model(entity)
        row = self.session.get(SqlModelStudent, source.user_id)
        if row is None:
            raise LookupError("Student disappeared during deletion")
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
