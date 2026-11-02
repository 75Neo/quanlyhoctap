"""Simple operations for registration period."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from typing import Any
from uuid import UUID

from returns.result import Failure, Result, Success

from app.modules.enrollment.domain.entities.registration_period import (
    RegistrationPeriod,
)
from app.modules.enrollment.domain.repositories.registration_period_repository import (
    RegistrationPeriodRepository,
)
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class UpdateRegistrationPeriod:
    key: tuple[str, ...]
    data: Mapping[str, Any]


class UpdateRegistrationPeriodHandler:
    def __init__(
        self,
        repository: RegistrationPeriodRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None] | None = None,
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def handle(
        self, command: UpdateRegistrationPeriod
    ) -> Result[RegistrationPeriod, ResourceError]:
        entity = self.repository.get_by_id(command.key[0])
        if entity is None:
            return Failure(ResourceNotFound("Registration Period"))
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in command.data.items()
        }
        if "status" in values:
            return Failure(
                ResourceConflict("Use the open/close registration period operations")
            )
        error = (
            self.validate_references({**vars(entity), **values})
            if self.validate_references
            else None
        )
        if error:
            return Failure(ResourceConflict(error))
        updated = replace(entity, **values)
        return self._write(lambda: self.repository.update(updated))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(
                ResourceConflict("Registration Period conflicts with existing data")
            )
