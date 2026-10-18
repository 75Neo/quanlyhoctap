from uuid import UUID

from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import Session, col, func, select

from app.modules.academic.domain.entities import Course, CoursePrerequisite
from app.modules.academic.domain.repositories import (
    CourseRepository,
    CourseStorageConflict,
)
from app.modules.academic.infrastructure.persistence.mappers import (
    SqlModelCourseMapper,
    SqlModelCoursePrerequisiteMapper,
)
from app.modules.academic.infrastructure.persistence.models import (
    SqlModelCourse,
    SqlModelCoursePrerequisite,
)


class SqlModelCourseRepository(CourseRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_page(
        self, page: int, limit: int, status: str | None = None
    ) -> list[Course]:
        query = select(SqlModelCourse)
        if status is not None:
            query = query.where(col(SqlModelCourse.status) == status)
        query = query.order_by(col(SqlModelCourse.code), col(SqlModelCourse.id))
        query = query.offset((page - 1) * limit).limit(limit)
        return [SqlModelCourseMapper.to_domain(row) for row in self.session.exec(query)]

    def count(self, status: str | None = None) -> int:
        query = select(func.count()).select_from(SqlModelCourse)
        if status is not None:
            query = query.where(col(SqlModelCourse.status) == status)
        return self.session.exec(query).one()

    def get_by_id(self, course_id: str) -> Course | None:
        row = self.session.get(SqlModelCourse, UUID(course_id))
        return SqlModelCourseMapper.to_domain(row) if row is not None else None

    def get_by_code(self, code: str) -> Course | None:
        row = self.session.exec(
            select(SqlModelCourse).where(SqlModelCourse.code == code)
        ).first()
        return SqlModelCourseMapper.to_domain(row) if row is not None else None

    def add(self, course: Course) -> Course:
        row = SqlModelCourseMapper.to_model(course)
        self.session.add(row)
        self._commit()
        self.session.refresh(row)
        return SqlModelCourseMapper.to_domain(row)

    def update(self, course: Course) -> Course:
        row = self._get_record(course.id)
        for key in ("code", "name", "credits", "description", "status", "updated_at"):
            setattr(row, key, getattr(course, key))
        self._commit()
        self.session.refresh(row)
        return SqlModelCourseMapper.to_domain(row)

    def remove(self, course: Course) -> Course:
        row = self._get_record(course.id)
        self.session.delete(row)
        self._commit()
        return course

    def list_prerequisites(self, course_id: str) -> list[CoursePrerequisite]:
        query = (
            select(SqlModelCoursePrerequisite)
            .where(SqlModelCoursePrerequisite.course_id == UUID(course_id))
            .order_by(col(SqlModelCoursePrerequisite.prerequisite_course_id))
        )
        return [
            SqlModelCoursePrerequisiteMapper.to_domain(row)
            for row in self.session.exec(query)
        ]

    def get_prerequisite(
        self, course_id: str, prerequisite_course_id: str
    ) -> CoursePrerequisite | None:
        row = self.session.get(
            SqlModelCoursePrerequisite, (UUID(course_id), UUID(prerequisite_course_id))
        )
        return (
            SqlModelCoursePrerequisiteMapper.to_domain(row) if row is not None else None
        )

    def add_prerequisite(self, prerequisite: CoursePrerequisite) -> CoursePrerequisite:
        row = SqlModelCoursePrerequisiteMapper.to_model(prerequisite)
        self.session.add(row)
        self._commit()
        return SqlModelCoursePrerequisiteMapper.to_domain(row)

    def update_prerequisite(
        self, prerequisite: CoursePrerequisite
    ) -> CoursePrerequisite:
        row = self.session.get(
            SqlModelCoursePrerequisite,
            (UUID(prerequisite.course_id), UUID(prerequisite.prerequisite_course_id)),
        )
        if row is None:
            raise LookupError("Course prerequisite not found")
        row.minimum_grade = prerequisite.minimum_grade
        self._commit()
        self.session.refresh(row)
        return SqlModelCoursePrerequisiteMapper.to_domain(row)

    def remove_prerequisite(self, prerequisite: CoursePrerequisite) -> None:
        row = self.session.get(
            SqlModelCoursePrerequisite,
            (UUID(prerequisite.course_id), UUID(prerequisite.prerequisite_course_id)),
        )
        if row is None:
            raise LookupError("Course prerequisite not found")
        self.session.delete(row)
        self._commit()

    def _get_record(self, course_id: str) -> SqlModelCourse:
        row = self.session.get(SqlModelCourse, UUID(course_id))
        if row is None:
            raise LookupError(f"Course {course_id} not found")
        return row

    def _commit(self) -> None:
        try:
            self.session.commit()
        except IntegrityError as error:
            self.session.rollback()
            raise CourseStorageConflict() from error
        except SQLAlchemyError:
            self.session.rollback()
            raise
