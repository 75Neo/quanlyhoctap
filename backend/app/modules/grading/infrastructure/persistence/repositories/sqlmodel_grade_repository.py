from uuid import UUID

from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import Session, col, func, select
from sqlmodel.sql.expression import SelectOfScalar

from app.modules.course_class.api import SqlModelTeachingAssignment
from app.modules.enrollment.api import SqlModelEnrollment
from app.modules.grading.domain.entities.grade import Grade
from app.modules.grading.domain.repositories.grade_repository import GradeRepository
from app.modules.grading.infrastructure.persistence.mappers.sqlmodel_grade_mapper import (
    SqlModelGradeMapper,
)
from app.modules.grading.infrastructure.persistence.models.sqlmodel_grade import (
    SqlModelGrade,
)
from app.modules.grading.infrastructure.persistence.models.sqlmodel_grade_component import (
    SqlModelGradeComponent,
)
from app.shared.errors import StorageConflict


class SqlModelGradeRepository(GradeRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_enrollment_id_and_grade_component_id(
        self, enrollment_id: str, grade_component_id: str
    ) -> Grade | None:
        row = self.session.get(
            SqlModelGrade, (UUID(enrollment_id), UUID(grade_component_id))
        )
        return SqlModelGradeMapper.to_domain(row) if row is not None else None

    def list_page(
        self,
        page: int,
        limit: int,
        lecturer_id: str | None = None,
        course_class_id: str | None = None,
    ) -> list[Grade]:
        statement = self._scoped(select(SqlModelGrade), lecturer_id, course_class_id)
        statement = statement.order_by(col(SqlModelGrade.enrollment_id))
        statement = statement.order_by(col(SqlModelGrade.grade_component_id))
        statement = statement.offset((page - 1) * limit).limit(limit)
        return [
            SqlModelGradeMapper.to_domain(row) for row in self.session.exec(statement)
        ]

    def count(
        self, lecturer_id: str | None = None, course_class_id: str | None = None
    ) -> int:
        statement = self._scoped(
            select(func.count()).select_from(SqlModelGrade),
            lecturer_id,
            course_class_id,
        )
        return self.session.exec(statement).one()

    @staticmethod
    def _scoped[T](
        statement: SelectOfScalar[T],
        lecturer_id: str | None,
        course_class_id: str | None,
    ) -> SelectOfScalar[T]:
        if lecturer_id is not None:
            statement = (
                statement.join(
                    SqlModelEnrollment,
                    col(SqlModelEnrollment.id) == col(SqlModelGrade.enrollment_id),
                )
                .join(
                    SqlModelTeachingAssignment,
                    col(SqlModelTeachingAssignment.course_class_id)
                    == col(SqlModelEnrollment.course_class_id),
                )
                .where(col(SqlModelTeachingAssignment.lecturer_id) == UUID(lecturer_id))
            )
        if course_class_id is not None:
            statement = statement.join(
                SqlModelGradeComponent,
                col(SqlModelGradeComponent.id) == col(SqlModelGrade.grade_component_id),
            ).where(col(SqlModelGradeComponent.course_class_id) == UUID(course_class_id))
        return statement

    def add(self, entity: Grade) -> Grade:
        row = SqlModelGradeMapper.to_model(entity)
        self.session.add(row)
        self._commit()
        self.session.refresh(row)
        return SqlModelGradeMapper.to_domain(row)

    def update(self, entity: Grade) -> Grade:
        source = SqlModelGradeMapper.to_model(entity)
        row = self.session.get(
            SqlModelGrade, (source.enrollment_id, source.grade_component_id)
        )
        if row is None:
            raise LookupError("Grade disappeared during update")
        for field in type(source).model_fields:
            if field not in ("enrollment_id", "grade_component_id"):
                setattr(row, field, getattr(source, field))
        self._commit()
        self.session.refresh(row)
        return SqlModelGradeMapper.to_domain(row)

    def remove(self, entity: Grade) -> None:
        source = SqlModelGradeMapper.to_model(entity)
        row = self.session.get(
            SqlModelGrade, (source.enrollment_id, source.grade_component_id)
        )
        if row is None:
            raise LookupError("Grade disappeared during deletion")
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
