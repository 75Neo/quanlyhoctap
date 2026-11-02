"""Close an open registration period, preventing further registrations."""

from dataclasses import dataclass, replace

from returns.result import Failure, Result, Success

from app.modules.enrollment.domain.entities.registration_period import (
    RegistrationPeriod,
)
from app.modules.enrollment.domain.repositories.registration_period_repository import (
    RegistrationPeriodRepository,
)
from app.modules.enrollment.domain.types import RegistrationPeriodStatus
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class CloseRegistrationPeriod:
    period_id: str


class CloseRegistrationPeriodHandler:
    def __init__(self, repository: RegistrationPeriodRepository) -> None:
        self.repository = repository

    def handle(
        self, command: CloseRegistrationPeriod
    ) -> Result[RegistrationPeriod, ResourceError]:
        period = self.repository.get_by_id(command.period_id)
        if period is None:
            return Failure(ResourceNotFound("Registration Period"))
        if period.status != RegistrationPeriodStatus.OPEN:
            return Failure(
                ResourceConflict("Only open registration periods can be closed")
            )
        try:
            return Success(
                self.repository.update(
                    replace(period, status=RegistrationPeriodStatus.CLOSED)
                )
            )
        except StorageConflict:
            return Failure(
                ResourceConflict("Registration Period conflicts with existing data")
            )
