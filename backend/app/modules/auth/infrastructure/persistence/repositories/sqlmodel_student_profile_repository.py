from uuid import UUID

from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import Session, col, func, select

from app.modules.auth.domain.entities import Student
from app.modules.auth.domain.repositories.profile_repositories import (
    StudentProfileRepository,
)
from app.modules.auth.infrastructure.persistence.mappers.sqlmodel_student_mapper import (
    SqlModelStudentMapper,
)
from app.modules.auth.infrastructure.persistence.models.sqlmodel_student import (
    SqlModelStudent,
)
from app.shared.resource_errors import StorageConflict


class SqlModelStudentProfileRepository(StudentProfileRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_user_id(self, user_id: str) -> Student | None:
        row = self.session.get(SqlModelStudent, UUID(user_id))
        return SqlModelStudentMapper.to_domain(row) if row is not None else None

    def list_page(self, page: int, limit: int) -> list[Student]:
        statement = select(SqlModelStudent)
        statement = statement.order_by(col(SqlModelStudent.user_id))
        statement = statement.offset((page - 1) * limit).limit(limit)
        return [
            SqlModelStudentMapper.to_domain(row) for row in self.session.exec(statement)
        ]

    def count(self) -> int:
        return self.session.exec(
            select(func.count()).select_from(SqlModelStudent)
        ).one()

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
