"""Open a scheduled registration period after validating its time window."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from typing import Any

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
class OpenRegistrationPeriod:
    period_id: str


class OpenRegistrationPeriodHandler:
    def __init__(
        self,
        repository: RegistrationPeriodRepository,
        validate: Callable[[Mapping[str, Any]], str | None],
    ) -> None:
        self.repository = repository
        self.validate = validate

    def handle(
        self, command: OpenRegistrationPeriod
    ) -> Result[RegistrationPeriod, ResourceError]:
        period = self.repository.get_by_id(command.period_id)
        if period is None:
            return Failure(ResourceNotFound("Registration Period"))
        if period.status != RegistrationPeriodStatus.SCHEDULED:
            return Failure(
                ResourceConflict("Only scheduled registration periods can be opened")
            )
        if datetime.now(UTC) >= period.end_at:
            return Failure(
                ResourceConflict("Cannot open an expired registration period")
            )
        updated = replace(period, status=RegistrationPeriodStatus.OPEN)
        error = self.validate(vars(updated))
        if error:
            return Failure(ResourceConflict(error))
        try:
            return Success(self.repository.update(updated))
        except StorageConflict:
            return Failure(
                ResourceConflict("Registration Period conflicts with existing data")
            )
