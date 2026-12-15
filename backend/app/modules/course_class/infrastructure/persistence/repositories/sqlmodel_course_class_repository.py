from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict
from typing import Any
from uuid import UUID

from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.sql.elements import ColumnElement
from sqlmodel import Session, col, func, select

from app.modules.academic.api import SqlModelCourse
from app.modules.course_class.domain.entities.class_schedule import ClassSchedule
from app.modules.course_class.domain.entities.course_class import CourseClass
from app.modules.course_class.domain.repositories.course_class_repository import (
    CourseClassRepository,
)
from app.modules.course_class.infrastructure.persistence.mappers.sqlmodel_class_schedule_mapper import (
    SqlModelClassScheduleMapper,
)
from app.modules.course_class.infrastructure.persistence.mappers.sqlmodel_course_class_mapper import (
    SqlModelCourseClassMapper,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_course_class import (
    SqlModelCourseClass,
)
from app.shared.errors import StorageConflict


class SqlModelCourseClassRepository(CourseClassRepository):
    def __init__(
        self,
        session: Session,
        stage_defaults: Callable[[Session, UUID], None] | None = None,
        remove_components: Callable[[Session, UUID], None] | None = None,
        validate_schedule: Callable[[Session, Mapping[str, Any]], str | None]
        | None = None,
    ) -> None:
        self.session = session
        self.stage_defaults = stage_defaults
        self.remove_components = remove_components
        self.validate_schedule = validate_schedule

    def get_by_id(self, id: str) -> CourseClass | None:
        row = self.session.get(SqlModelCourseClass, UUID(id))
        return SqlModelCourseClassMapper.to_domain(row) if row is not None else None

    @staticmethod
    def _filters(
        course_id: str | None,
        semester_id: str | None,
        status: str | None,
        search: str | None,
    ) -> list[ColumnElement[bool]]:
        conditions: list[ColumnElement[bool]] = []
        if course_id is not None:
            conditions.append(col(SqlModelCourseClass.course_id) == UUID(course_id))
        if semester_id is not None:
            conditions.append(col(SqlModelCourseClass.semester_id) == UUID(semester_id))
        if status is not None:
            conditions.append(col(SqlModelCourseClass.status) == status)
        if search and (term := search.strip()):
            matching_courses = select(SqlModelCourse.id).where(
                or_(
                    col(SqlModelCourse.code).icontains(term, autoescape=True),
                    col(SqlModelCourse.name).icontains(term, autoescape=True),
                )
            )
            conditions.append(
                or_(
                    col(SqlModelCourseClass.class_code).icontains(
                        term, autoescape=True
                    ),
                    col(SqlModelCourseClass.course_id).in_(matching_courses),
                )
            )
        return conditions

    def list_page(
        self,
        page: int,
        limit: int,
        course_id: str | None = None,
        semester_id: str | None = None,
        status: str | None = None,
        search: str | None = None,
    ) -> list[CourseClass]:
        statement = select(SqlModelCourseClass).where(
            *self._filters(course_id, semester_id, status, search)
        )
        statement = statement.order_by(col(SqlModelCourseClass.id))
        statement = statement.offset((page - 1) * limit).limit(limit)
        return [
            SqlModelCourseClassMapper.to_domain(row)
            for row in self.session.exec(statement)
        ]

    def count(
        self,
        course_id: str | None = None,
        semester_id: str | None = None,
        status: str | None = None,
        search: str | None = None,
    ) -> int:
        return self.session.exec(
            select(func.count())
            .select_from(SqlModelCourseClass)
            .where(*self._filters(course_id, semester_id, status, search))
        ).one()

    def add(self, entity: CourseClass) -> CourseClass:
        return self.add_with_schedules(entity, ())

    def add_with_schedules(
        self, entity: CourseClass, schedules: Sequence[ClassSchedule]
    ) -> CourseClass:
        row = SqlModelCourseClassMapper.to_model(entity)
        try:
            self.session.add(row)
            self.session.flush()
            if self.stage_defaults is not None:
                self.stage_defaults(self.session, row.id)
            for schedule in schedules:
                if self.validate_schedule is not None:
                    error = self.validate_schedule(self.session, asdict(schedule))
                    if error:
                        raise ValueError(error)
                self.session.add(SqlModelClassScheduleMapper.to_model(schedule))
                # A subsequent schedule must see every previous schedule for conflicts.
                self.session.flush()
            self.session.commit()
        except IntegrityError as error:
            self.session.rollback()
            raise StorageConflict() from error
        except Exception:
            self.session.rollback()
            raise
        self.session.refresh(row)
        return SqlModelCourseClassMapper.to_domain(row)

    def update(self, entity: CourseClass) -> CourseClass:
        source = SqlModelCourseClassMapper.to_model(entity)
        row = self.session.get(SqlModelCourseClass, source.id)
        if row is None:
            raise LookupError("CourseClass disappeared during update")
        for field in type(source).model_fields:
            if field not in ("id",):
                setattr(row, field, getattr(source, field))
        self._commit()
        self.session.refresh(row)
        return SqlModelCourseClassMapper.to_domain(row)

    def remove(self, entity: CourseClass) -> None:
        source = SqlModelCourseClassMapper.to_model(entity)
        row = self.session.get(SqlModelCourseClass, source.id)
        if row is None:
            raise LookupError("CourseClass disappeared during deletion")
        if self.remove_components is not None:
            self.remove_components(self.session, row.id)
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
