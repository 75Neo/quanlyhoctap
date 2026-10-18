"""Read-only queries exposed by the registration module."""

from uuid import UUID

from sqlmodel import Session, col, select

from app.modules.registration.infrastructure.persistence.models.sqlmodel_registration_period import (
    SqlModelRegistrationPeriod,
)


class SqlModelRegistrationDependencies:
    def __init__(self, session: Session) -> None:
        self.session = session

    def has_semester(self, semester_id: str) -> bool:
        return (
            self.session.exec(
                select(SqlModelRegistrationPeriod.id).where(
                    col(SqlModelRegistrationPeriod.semester_id) == UUID(semester_id)
                )
            ).first()
            is not None
        )
