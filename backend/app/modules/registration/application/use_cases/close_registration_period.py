"""Close an open registration period, preventing further registrations."""

from dataclasses import replace

from app.modules.registration.domain.entities.registration_period import (
    RegistrationPeriod,
)
from app.modules.registration.domain.enums import RegistrationPeriodStatus
from app.modules.registration.domain.repositories.registration_period_repository import (
    RegistrationPeriodRepository,
)
from app.shared.resource_errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)
from app.shared.result import Err, Ok, Result


class CloseRegistrationPeriodUseCase:
    def __init__(self, repository: RegistrationPeriodRepository) -> None:
        self.repository = repository

    def execute(self, period_id: str) -> Result[RegistrationPeriod, ResourceError]:
        period = self.repository.get_by_id(period_id)
        if period is None:
            return Err(ResourceNotFound("Registration Period"))
        if period.status != RegistrationPeriodStatus.OPEN:
            return Err(ResourceConflict("Only open registration periods can be closed"))
        try:
            return Ok(
                self.repository.update(
                    replace(period, status=RegistrationPeriodStatus.CLOSED)
                )
            )
        except StorageConflict:
            return Err(
                ResourceConflict("Registration Period conflicts with existing data")
            )
