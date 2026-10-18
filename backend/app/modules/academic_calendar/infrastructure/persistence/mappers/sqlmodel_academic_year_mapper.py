from uuid import UUID

from app.modules.academic_calendar.domain.entities import AcademicYear
from app.modules.academic_calendar.infrastructure.persistence.models import (
    SqlModelAcademicYear,
)
from app.shared.persistence import from_persisted


class SqlModelAcademicYearMapper:
    @staticmethod
    def to_model(year: AcademicYear) -> SqlModelAcademicYear:
        return SqlModelAcademicYear(
            id=UUID(year.id),
            code=year.code,
            start_year=year.start_year,
            end_year=year.end_year,
            start_date=year.start_date,
            end_date=year.end_date,
            status=year.status,
        )

    @staticmethod
    def to_domain(model: SqlModelAcademicYear) -> AcademicYear:
        return from_persisted(
            AcademicYear(
                id=str(model.id),
                code=model.code,
                start_year=model.start_year,
                end_year=model.end_year,
                start_date=model.start_date,
                end_date=model.end_date,
                status=model.status,
            ).validate()
        )
