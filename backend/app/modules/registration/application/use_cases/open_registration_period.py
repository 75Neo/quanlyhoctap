"""Open a scheduled registration period after validating its time window."""

from collections.abc import Callable, Mapping
from dataclasses import replace
from datetime import UTC, datetime
from typing import Any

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


class OpenRegistrationPeriodUseCase:
    def __init__(
        self,
        repository: RegistrationPeriodRepository,
        validate: Callable[[Mapping[str, Any]], str | None],
    ) -> None:
        self.repository = repository
        self.validate = validate

    def execute(self, period_id: str) -> Result[RegistrationPeriod, ResourceError]:
        period = self.repository.get_by_id(period_id)
        if period is None:
            return Err(ResourceNotFound("Registration Period"))
        if period.status != RegistrationPeriodStatus.SCHEDULED:
            return Err(
                ResourceConflict("Only scheduled registration periods can be opened")
            )
        if datetime.now(UTC) >= period.end_at:
            return Err(ResourceConflict("Cannot open an expired registration period"))
        updated = replace(period, status=RegistrationPeriodStatus.OPEN)
        error = self.validate(vars(updated))
        if error:
            return Err(ResourceConflict(error))
        try:
            return Ok(self.repository.update(updated))
        except StorageConflict:
            return Err(
                ResourceConflict("Registration Period conflicts with existing data")
            )
