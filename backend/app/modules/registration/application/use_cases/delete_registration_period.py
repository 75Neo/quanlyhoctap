"""Simple operations for registration period."""

from collections.abc import Callable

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


class DeleteRegistrationPeriodUseCase:
    def __init__(
        self,
        repository: RegistrationPeriodRepository,
        is_referenced: Callable[[str], bool],
    ) -> None:
        self.repository = repository
        self.is_referenced = is_referenced

    def execute(self, key: tuple[str, ...]) -> Result[None, ResourceError]:
        entity = self.repository.get_by_id(key[0])
        if entity is None:
            return Err(ResourceNotFound("Registration Period"))
        if self.is_referenced(key[0]):
            return Err(ResourceConflict("Registration period has enrollment records"))
        return self._write(lambda: self.repository.remove(entity))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Ok(callback())
        except StorageConflict:
            return Err(
                ResourceConflict("Registration Period conflicts with existing data")
            )
