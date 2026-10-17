from uuid import UUID

from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import Session, col, func, select

from app.modules.academic_calendar.domain.entities import AcademicYear
from app.modules.academic_calendar.domain.repositories import (
    AcademicYearRepository,
    CalendarStorageConflict,
)
from app.modules.academic_calendar.infrastructure.persistence.mappers import (
    SqlModelAcademicYearMapper,
)
from app.modules.academic_calendar.infrastructure.persistence.models import (
    SqlModelAcademicYear,
)


class SqlModelAcademicYearRepository(AcademicYearRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_page(
        self, page: int, limit: int, status: str | None = None
    ) -> list[AcademicYear]:
        query = select(SqlModelAcademicYear)
        if status is not None:
            query = query.where(col(SqlModelAcademicYear.status) == status)
        query = (
            query.order_by(
                col(SqlModelAcademicYear.start_year), col(SqlModelAcademicYear.id)
            )
            .offset((page - 1) * limit)
            .limit(limit)
        )
        return [
            SqlModelAcademicYearMapper.to_domain(row)
            for row in self.session.exec(query)
        ]

    def count(self, status: str | None = None) -> int:
        query = select(func.count()).select_from(SqlModelAcademicYear)
        if status is not None:
            query = query.where(col(SqlModelAcademicYear.status) == status)
        return self.session.exec(query).one()

    def get_by_id(self, academic_year_id: str) -> AcademicYear | None:
        row = self.session.get(SqlModelAcademicYear, UUID(academic_year_id))
        return SqlModelAcademicYearMapper.to_domain(row) if row is not None else None

    def get_by_code(self, code: str) -> AcademicYear | None:
        row = self.session.exec(
            select(SqlModelAcademicYear).where(SqlModelAcademicYear.code == code)
        ).first()
        return SqlModelAcademicYearMapper.to_domain(row) if row is not None else None

    def add(self, academic_year: AcademicYear) -> AcademicYear:
        row = SqlModelAcademicYearMapper.to_model(academic_year)
        self.session.add(row)
        self._commit()
        self.session.refresh(row)
        return SqlModelAcademicYearMapper.to_domain(row)

    def update(self, academic_year: AcademicYear) -> AcademicYear:
        row = self._get_record(academic_year.id)
        for key in (
            "code",
            "start_year",
            "end_year",
            "start_date",
            "end_date",
            "status",
        ):
            setattr(row, key, getattr(academic_year, key))
        self._commit()
        self.session.refresh(row)
        return SqlModelAcademicYearMapper.to_domain(row)

    def remove(self, academic_year: AcademicYear) -> AcademicYear:
        row = self._get_record(academic_year.id)
        self.session.delete(row)
        self._commit()
        return academic_year

    def _get_record(self, id: str) -> SqlModelAcademicYear:
        row = self.session.get(SqlModelAcademicYear, UUID(id))
        if row is None:
            raise LookupError(f"Academic year {id} not found")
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
