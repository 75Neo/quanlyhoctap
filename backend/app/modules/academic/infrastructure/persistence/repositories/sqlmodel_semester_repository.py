from uuid import UUID

from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.sql.elements import ColumnElement
from sqlmodel import Session, col, func, select

from app.modules.academic.domain.entities import Semester
from app.modules.academic.domain.repositories import (
    CalendarStorageConflict,
    SemesterRepository,
)
from app.modules.academic.infrastructure.persistence.mappers import (
    SqlModelSemesterMapper,
)
from app.modules.academic.infrastructure.persistence.models import (
    SqlModelSemester,
)


class SqlModelSemesterRepository(SemesterRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    @staticmethod
    def _filters(
        academic_year_id: str | None, status: str | None, search: str | None
    ) -> list[ColumnElement[bool]]:
        conditions: list[ColumnElement[bool]] = []
        if academic_year_id is not None:
            conditions.append(
                col(SqlModelSemester.academic_year_id) == UUID(academic_year_id)
            )
        if status is not None:
            conditions.append(col(SqlModelSemester.status) == status)
        if search:
            conditions.append(
                col(SqlModelSemester.name).icontains(search, autoescape=True)
            )
        return conditions

    def list_page(
        self,
        page: int,
        limit: int,
        academic_year_id: str | None = None,
        status: str | None = None,
        *,
        search: str | None = None,
    ) -> list[Semester]:
        query = (
            select(SqlModelSemester)
            .where(*self._filters(academic_year_id, status, search))
            .order_by(col(SqlModelSemester.start_date), col(SqlModelSemester.id))
            .offset((page - 1) * limit)
            .limit(limit)
        )
        return [
            SqlModelSemesterMapper.to_domain(row) for row in self.session.exec(query)
        ]

    def count(
        self,
        academic_year_id: str | None = None,
        status: str | None = None,
        *,
        search: str | None = None,
    ) -> int:
        query = (
            select(func.count())
            .select_from(SqlModelSemester)
            .where(*self._filters(academic_year_id, status, search))
        )
        return self.session.exec(query).one()

    def list_by_academic_year(self, academic_year_id: str) -> list[Semester]:
        rows = self.session.exec(
            select(SqlModelSemester).where(
                col(SqlModelSemester.academic_year_id) == UUID(academic_year_id)
            )
        ).all()
        return [SqlModelSemesterMapper.to_domain(row) for row in rows]

    def get_by_id(self, semester_id: str) -> Semester | None:
        row = self.session.get(SqlModelSemester, UUID(semester_id))
        return SqlModelSemesterMapper.to_domain(row) if row is not None else None

    def get_by_academic_year_and_number(
        self, academic_year_id: str, semester_no: int
    ) -> Semester | None:
        row = self.session.exec(
            select(SqlModelSemester).where(
                col(SqlModelSemester.academic_year_id) == UUID(academic_year_id),
                col(SqlModelSemester.semester_no) == semester_no,
            )
        ).first()
        return SqlModelSemesterMapper.to_domain(row) if row is not None else None

    def add(self, semester: Semester) -> Semester:
        row = SqlModelSemesterMapper.to_model(semester)
        self.session.add(row)
        self._commit()
        self.session.refresh(row)
        return SqlModelSemesterMapper.to_domain(row)

    def update(self, semester: Semester) -> Semester:
        row = self._get_record(semester.id)
        for key in ("semester_no", "name", "start_date", "end_date", "status"):
            setattr(row, key, getattr(semester, key))
        self._commit()
        self.session.refresh(row)
        return SqlModelSemesterMapper.to_domain(row)

    def remove(self, semester: Semester) -> Semester:
        row = self._get_record(semester.id)
        self.session.delete(row)
        self._commit()
        return semester

    def _get_record(self, id: str) -> SqlModelSemester:
        row = self.session.get(SqlModelSemester, UUID(id))
        if row is None:
            raise LookupError(f"Semester {id} not found")
        return row

    def _commit(self) -> None:
        try:
            self.session.commit()
        except IntegrityError as error:
            self.session.rollback()
            raise CalendarStorageConflict() from error
        except SQLAlchemyError:
            self.session.rollback()
            raise
