from uuid import UUID

from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.sql.elements import ColumnElement
from sqlmodel import Session, col, func, select

from app.modules.academic.domain.entities import Curriculum, CurriculumCourse
from app.modules.academic.domain.repositories import (
    CurriculumRepository,
    CurriculumStorageConflict,
)
from app.modules.academic.infrastructure.persistence.mappers import (
    SqlModelCurriculumCourseMapper,
    SqlModelCurriculumMapper,
)
from app.modules.academic.infrastructure.persistence.models import (
    SqlModelCurriculum,
    SqlModelCurriculumCourse,
)


class SqlModelCurriculumRepository(CurriculumRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def uses_course(self, course_id: str) -> bool:
        return (
            self.session.exec(
                select(SqlModelCurriculumCourse)
                .where(col(SqlModelCurriculumCourse.course_id) == UUID(course_id))
                .limit(1)
            ).first()
            is not None
        )

    def get_by_code(self, code: str) -> Curriculum | None:
        record = self.session.exec(
            select(SqlModelCurriculum).where(SqlModelCurriculum.code == code)
        ).first()
        return (
            SqlModelCurriculumMapper.to_domain(record) if record is not None else None
        )

    def get_by_id(self, curriculum_id: str) -> Curriculum | None:
        record = self.session.get(SqlModelCurriculum, UUID(curriculum_id))
        return (
            SqlModelCurriculumMapper.to_domain(record) if record is not None else None
        )

    @staticmethod
    def _filters(status: str | None, search: str | None) -> list[ColumnElement[bool]]:
        conditions: list[ColumnElement[bool]] = []
        if status is not None:
            conditions.append(col(SqlModelCurriculum.status) == status)
        if search:
            conditions.append(
                or_(
                    col(SqlModelCurriculum.code).icontains(search, autoescape=True),
                    col(SqlModelCurriculum.name).icontains(search, autoescape=True),
                )
            )
        return conditions

    def list_page(
        self,
        page: int,
        limit: int,
        status: str | None = None,
        *,
        search: str | None = None,
    ) -> list[Curriculum]:
        query = (
            select(SqlModelCurriculum)
            .where(*self._filters(status, search))
            .order_by(col(SqlModelCurriculum.code), col(SqlModelCurriculum.id))
            .offset((page - 1) * limit)
            .limit(limit)
        )
        return [
            SqlModelCurriculumMapper.to_domain(row) for row in self.session.exec(query)
        ]

    def count(self, status: str | None = None, *, search: str | None = None) -> int:
        query = (
            select(func.count())
            .select_from(SqlModelCurriculum)
            .where(*self._filters(status, search))
        )
        return self.session.exec(query).one()

    def add(self, curriculum: Curriculum) -> Curriculum:
        record = SqlModelCurriculumMapper.to_model(curriculum)
        self.session.add(record)
        self._commit()
        self.session.refresh(record)
        return SqlModelCurriculumMapper.to_domain(record)

    def update(self, curriculum: Curriculum) -> Curriculum:
        record = self._get_record(curriculum.id, lock=True)
        self._update_record(record, curriculum)
        self._commit()
        self.session.refresh(record)
        return SqlModelCurriculumMapper.to_domain(record)

    def remove(self, curriculum: Curriculum) -> None:
        row = self._get_record(curriculum.id, lock=True)
        if row.version_no != curriculum.version_no:
            raise CurriculumStorageConflict("Curriculum changed; reload and retry")
        if (
            self.session.exec(
                select(SqlModelCurriculumCourse).where(
                    col(SqlModelCurriculumCourse.curriculum_id) == UUID(curriculum.id)
                )
            ).first()
            is not None
        ):
            raise CurriculumStorageConflict("Remove curriculum courses before deleting")
        self.session.delete(row)
        self._commit()

    def list_courses(self, curriculum_id: str) -> list[CurriculumCourse]:
        query = (
            select(SqlModelCurriculumCourse)
            .where(col(SqlModelCurriculumCourse.curriculum_id) == UUID(curriculum_id))
            .order_by(
                col(SqlModelCurriculumCourse.recommended_semester),
                col(SqlModelCurriculumCourse.course_id),
            )
        )
        return [
            SqlModelCurriculumCourseMapper.to_domain(row)
            for row in self.session.exec(query)
        ]

    def get_course(self, curriculum_id: str, course_id: str) -> CurriculumCourse | None:
        row = self._get_course_record(curriculum_id, course_id)
        return (
            SqlModelCurriculumCourseMapper.to_domain(row) if row is not None else None
        )

    def add_course(
        self, course: CurriculumCourse, curriculum: Curriculum
    ) -> CurriculumCourse:
        parent = self._get_record(curriculum.id, lock=True)
        self._update_record(parent, curriculum)
        self.session.add(SqlModelCurriculumCourseMapper.to_model(course))
        self._commit()
        return course

    def update_course(
        self, course: CurriculumCourse, curriculum: Curriculum
    ) -> CurriculumCourse:
        parent = self._get_record(curriculum.id, lock=True)
        row = self._get_course_record(course.curriculum_id, course.course_id)
        if row is None:
            raise LookupError("Curriculum course not found")
        row.recommended_semester = course.recommended_semester
        row.is_required = course.is_required
        row.course_group = course.course_group
        self._update_record(parent, curriculum)
        self._commit()
        return SqlModelCurriculumCourseMapper.to_domain(row)

    def remove_course(self, course: CurriculumCourse, curriculum: Curriculum) -> None:
        parent = self._get_record(curriculum.id, lock=True)
        row = self._get_course_record(course.curriculum_id, course.course_id)
        if row is None:
            raise LookupError("Curriculum course not found")
        self.session.delete(row)
        self._update_record(parent, curriculum)
        self._commit()

    def _get_record(self, id: str, *, lock: bool = False) -> SqlModelCurriculum:
        if lock:
            row = self.session.exec(
                select(SqlModelCurriculum)
                .where(col(SqlModelCurriculum.id) == UUID(id))
                .with_for_update()
                .execution_options(populate_existing=True)
            ).one_or_none()
            if row is None:
                raise LookupError(f"Curriculum {id} not found")
            return row
        row = self.session.get(SqlModelCurriculum, UUID(id))
        if row is None:
            raise LookupError(f"Curriculum {id} not found")
        return row

    def _get_course_record(
        self, curriculum_id: str, course_id: str
    ) -> SqlModelCurriculumCourse | None:
        return self.session.get(
            SqlModelCurriculumCourse, (UUID(curriculum_id), UUID(course_id))
        )

    @staticmethod
    def _update_record(row: SqlModelCurriculum, curriculum: Curriculum) -> None:
        if row.version_no != curriculum.version_no - 1:
            raise CurriculumStorageConflict("Curriculum changed; reload and retry")
        for name in (
            "code",
            "name",
            "status",
            "version_no",
            "total_credits",
            "updated_at",
        ):
            setattr(row, name, getattr(curriculum, name))

    def _commit(self) -> None:
        try:
            self.session.commit()
        except IntegrityError as error:
            self.session.rollback()
            raise CurriculumStorageConflict() from error
        except SQLAlchemyError:
            self.session.rollback()
            raise
