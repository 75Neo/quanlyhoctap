from uuid import UUID

from app.modules.academic_calendar.domain.entities import Semester
from app.modules.academic_calendar.infrastructure.persistence.models import (
    SqlModelSemester,
)
from app.shared.persistence import from_persisted


class SqlModelSemesterMapper:
    @staticmethod
    def to_model(semester: Semester) -> SqlModelSemester:
        return SqlModelSemester(
            id=UUID(semester.id),
            academic_year_id=UUID(semester.academic_year_id),
            semester_no=semester.semester_no,
            name=semester.name,
            start_date=semester.start_date,
            end_date=semester.end_date,
            status=semester.status,
        )

    @staticmethod
    def to_domain(model: SqlModelSemester) -> Semester:
        return from_persisted(
            Semester(
                id=str(model.id),
                academic_year_id=str(model.academic_year_id),
                semester_no=model.semester_no,
                name=model.name,
                start_date=model.start_date,
                end_date=model.end_date,
                status=model.status,
            ).validate()
        )
