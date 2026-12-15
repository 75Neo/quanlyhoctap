from uuid import UUID

from sqlalchemy import ColumnElement
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import Session, col, func, select

from app.modules.auth.api import SqlModelStudent
from app.modules.enrollment.domain.entities.enrollment import Enrollment
from app.modules.enrollment.domain.repositories.enrollment_repository import (
    EnrollmentRepository,
)
from app.modules.enrollment.domain.types import EnrollmentStatus
from app.modules.enrollment.infrastructure.persistence.mappers.sqlmodel_enrollment_mapper import (
    SqlModelEnrollmentMapper,
)
from app.modules.enrollment.infrastructure.persistence.models.sqlmodel_enrollment import (
    SqlModelEnrollment,
)
from app.shared.errors import StorageConflict


class SqlModelEnrollmentRepository(EnrollmentRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, id: str) -> Enrollment | None:
        row = self.session.get(SqlModelEnrollment, UUID(id))
        return SqlModelEnrollmentMapper.to_domain(row) if row is not None else None

    def get_by_student_and_class(
        self, student_id: str, course_class_id: str
    ) -> Enrollment | None:
        row = self.session.exec(
            select(SqlModelEnrollment).where(
                SqlModelEnrollment.student_id == UUID(student_id),
                SqlModelEnrollment.course_class_id == UUID(course_class_id),
            )
        ).first()
        return SqlModelEnrollmentMapper.to_domain(row) if row is not None else None

    def list_page(
        self,
        page: int,
        limit: int,
        course_class_id: str | None = None,
        status: EnrollmentStatus | None = None,
        search: str | None = None,
    ) -> list[Enrollment]:
        statement = select(SqlModelEnrollment).where(
            *self._filters(course_class_id, status, search)
        )
        statement = statement.order_by(col(SqlModelEnrollment.id))
        statement = statement.offset((page - 1) * limit).limit(limit)
        return [
            SqlModelEnrollmentMapper.to_domain(row)
            for row in self.session.exec(statement)
        ]

    def count(
        self,
        course_class_id: str | None = None,
        status: EnrollmentStatus | None = None,
        search: str | None = None,
    ) -> int:
        return self.session.exec(
            select(func.count())
            .select_from(SqlModelEnrollment)
            .where(*self._filters(course_class_id, status, search))
        ).one()

    @staticmethod
    def _filters(
        course_class_id: str | None,
        status: EnrollmentStatus | None,
        search: str | None,
    ) -> list[ColumnElement[bool]]:
        conditions: list[ColumnElement[bool]] = []
        if course_class_id is not None:
            conditions.append(
                col(SqlModelEnrollment.course_class_id) == UUID(course_class_id)
            )
        if status is not None:
            conditions.append(col(SqlModelEnrollment.status) == status)
        if search and (term := search.strip()):
            matching_students = select(SqlModelStudent.user_id).where(
                col(SqlModelStudent.student_code).icontains(term, autoescape=True)
            )
            conditions.append(col(SqlModelEnrollment.student_id).in_(matching_students))
        return conditions

    def list_student_page(
        self, student_id: str, page: int, limit: int
    ) -> list[Enrollment]:
        rows = self.session.exec(
            select(SqlModelEnrollment)
            .where(SqlModelEnrollment.student_id == UUID(student_id))
            .order_by(
                col(SqlModelEnrollment.registered_at).desc(),
                col(SqlModelEnrollment.id),
            )
            .offset((page - 1) * limit)
            .limit(limit)
        ).all()
        return [SqlModelEnrollmentMapper.to_domain(row) for row in rows]

    def count_student(self, student_id: str) -> int:
        return self.session.exec(
            select(func.count())
            .select_from(SqlModelEnrollment)
            .where(SqlModelEnrollment.student_id == UUID(student_id))
        ).one()

    def add(self, entity: Enrollment) -> Enrollment:
        row = SqlModelEnrollmentMapper.to_model(entity)
        self.session.add(row)
        self._commit()
        self.session.refresh(row)
        return SqlModelEnrollmentMapper.to_domain(row)

    def update(self, entity: Enrollment) -> Enrollment:
        source = SqlModelEnrollmentMapper.to_model(entity)
        row = self.session.get(SqlModelEnrollment, source.id)
        if row is None:
            raise LookupError("Enrollment disappeared during update")
        for field in type(source).model_fields:
            if field not in ("id",):
                setattr(row, field, getattr(source, field))
        self._commit()
        self.session.refresh(row)
        return SqlModelEnrollmentMapper.to_domain(row)

    def remove(self, entity: Enrollment) -> None:
        source = SqlModelEnrollmentMapper.to_model(entity)
        row = self.session.get(SqlModelEnrollment, source.id)
        if row is None:
            raise LookupError("Enrollment disappeared during deletion")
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
