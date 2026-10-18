"""Simple operations for registration period."""

from collections.abc import Callable, Mapping
from typing import Any
from uuid import UUID, uuid4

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
    StorageConflict,
)
from app.shared.result import Err, Ok, Result


class CreateRegistrationPeriodUseCase:
    def __init__(
        self,
        repository: RegistrationPeriodRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None] | None = None,
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def execute(
        self, data: Mapping[str, Any]
    ) -> Result[RegistrationPeriod, ResourceError]:
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in data.items()
        }
        values["id"] = str(uuid4())
        values["status"] = RegistrationPeriodStatus.SCHEDULED
        error = self.validate_references(values) if self.validate_references else None
        if error:
            return Err(ResourceConflict(error))
        return self._write(lambda: self.repository.add(RegistrationPeriod(**values)))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Ok(callback())
        except StorageConflict:
            return Err(
                ResourceConflict("Registration Period conflicts with existing data")
            )
