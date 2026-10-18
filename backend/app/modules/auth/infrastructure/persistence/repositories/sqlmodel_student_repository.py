from uuid import UUID

from sqlalchemy.exc import SQLAlchemyError
from sqlmodel import Session, col, select

from app.modules.auth.domain.entities import Student
from app.modules.auth.domain.repositories import StudentRepository
from app.modules.auth.infrastructure.persistence.mappers import SqlModelStudentMapper
from app.modules.auth.infrastructure.persistence.models import SqlModelStudent


class SqlModelStudentRepository(StudentRepository):
    """Student profile persistence with 1-based pagination and committed writes."""

    def __init__(self, session: Session):
        self.session = session

    def has_students_in_curriculum(self, curriculum_id: str) -> bool:
        return (
            self.session.exec(
                select(SqlModelStudent)
                .where(col(SqlModelStudent.curriculum_id) == UUID(curriculum_id))
                .limit(1)
            ).first()
            is not None
        )

    def get_students(self, page: int, limit: int) -> list[Student]:
        if page < 1 or limit < 1:
            raise ValueError("page and limit must be greater than zero")

        statement = (
            select(SqlModelStudent)
            .order_by(col(SqlModelStudent.student_code), col(SqlModelStudent.user_id))
            .offset((page - 1) * limit)
            .limit(limit)
        )
        return [
            SqlModelStudentMapper.to_domain(student)
            for student in self.session.exec(statement)
        ]

    def add_student(self, student: Student) -> Student:
        record = SqlModelStudentMapper.to_model(student)
        self.session.add(record)
        self._commit()
        self.session.refresh(record)
        return SqlModelStudentMapper.to_domain(record)

    def remove_student(self, student: Student) -> Student:
        record = self._get_record(student.user_id)
        removed = SqlModelStudentMapper.to_domain(record)
        self.session.delete(record)
        self._commit()
        return removed

    def get_student(self, user_id: str) -> Student:
        return SqlModelStudentMapper.to_domain(self._get_record(user_id))

    def update_student(self, student: Student) -> Student:
        record = self._get_record(student.user_id)
        updated = SqlModelStudentMapper.to_model(student)
        for field in updated.model_fields:
            setattr(record, field, getattr(updated, field))
        self._commit()
        self.session.refresh(record)
        return SqlModelStudentMapper.to_domain(record)

    def _get_record(self, user_id: str) -> SqlModelStudent:
        record = self.session.get(
            SqlModelStudent, SqlModelStudentMapper.to_persistence_id(user_id)
        )
        if record is None:
            raise LookupError(f"Student {user_id} not found")
        return record

    def _commit(self) -> None:
        try:
            self.session.commit()
        except SQLAlchemyError:
            self.session.rollback()
            raise
