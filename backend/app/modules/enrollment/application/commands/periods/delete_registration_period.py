"""Simple operations for registration period."""

from collections.abc import Callable
from dataclasses import dataclass

from returns.result import Failure, Result, Success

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
class DeleteRegistrationPeriod:
    key: tuple[str, ...]


class DeleteRegistrationPeriodHandler:
    def __init__(
        self,
        repository: RegistrationPeriodRepository,
        is_referenced: Callable[[str], bool],
    ) -> None:
        self.repository = repository
        self.is_referenced = is_referenced

    def handle(self, command: DeleteRegistrationPeriod) -> Result[None, ResourceError]:
        entity = self.repository.get_by_id(command.key[0])
        if entity is None:
            return Failure(ResourceNotFound("Registration Period"))
        if self.is_referenced(command.key[0]):
            return Failure(
                ResourceConflict("Registration period has enrollment records")
            )
        return self._write(lambda: self.repository.remove(entity))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(
                ResourceConflict("Registration Period conflicts with existing data")
            )
