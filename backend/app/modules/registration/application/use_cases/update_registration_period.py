"""Simple operations for registration period."""

from collections.abc import Callable, Mapping
from dataclasses import replace
from typing import Any
from uuid import UUID

from app.modules.registration.domain.entities.registration_period import (
    RegistrationPeriod,
)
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


class UpdateRegistrationPeriodUseCase:
    def __init__(
        self,
        repository: RegistrationPeriodRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None] | None = None,
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def execute(
        self, key: tuple[str, ...], data: Mapping[str, Any]
    ) -> Result[RegistrationPeriod, ResourceError]:
        entity = self.repository.get_by_id(key[0])
        if entity is None:
            return Err(ResourceNotFound("Registration Period"))
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in data.items()
        }
        if "status" in values:
            return Err(
                ResourceConflict("Use the open/close registration period operations")
            )
        error = (
            self.validate_references({**vars(entity), **values})
            if self.validate_references
            else None
        )
        if error:
            return Err(ResourceConflict(error))
        updated = replace(entity, **values)
        return self._write(lambda: self.repository.update(updated))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Ok(callback())
        except StorageConflict:
            return Err(
                ResourceConflict("Registration Period conflicts with existing data")
            )
