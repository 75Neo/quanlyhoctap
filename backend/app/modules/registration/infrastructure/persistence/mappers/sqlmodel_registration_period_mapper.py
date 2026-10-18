from app.modules.registration.domain.entities.registration_period import (
    RegistrationPeriod,
)
from app.modules.registration.infrastructure.persistence.models.sqlmodel_registration_period import (
    SqlModelRegistrationPeriod,
)


class SqlModelRegistrationPeriodMapper:
    @staticmethod
    def to_model(entity: RegistrationPeriod) -> SqlModelRegistrationPeriod:
        return SqlModelRegistrationPeriod.model_validate(
            {
                "id": entity.id,
                "semester_id": entity.semester_id,
                "name": entity.name,
                "start_at": entity.start_at,
                "end_at": entity.end_at,
                "cancel_until": entity.cancel_until,
                "max_credits": entity.max_credits,
                "status": entity.status,
            }
        )

    @staticmethod
    def to_domain(record: SqlModelRegistrationPeriod) -> RegistrationPeriod:
        return RegistrationPeriod(
            id=str(record.id),
            semester_id=str(record.semester_id),
            name=record.name,
            start_at=record.start_at,
            end_at=record.end_at,
            cancel_until=record.cancel_until,
            max_credits=record.max_credits,
            status=record.status,
        )
