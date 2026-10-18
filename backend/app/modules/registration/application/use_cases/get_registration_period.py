"""Simple operations for registration period."""

from app.modules.registration.domain.entities.registration_period import (
    RegistrationPeriod,
)
from app.modules.registration.domain.repositories.registration_period_repository import (
    RegistrationPeriodRepository,
)
from app.shared.resource_errors import (
    ResourceError,
    ResourceNotFound,
)
from app.shared.result import Err, Ok, Result


class GetRegistrationPeriodUseCase:
    def __init__(self, repository: RegistrationPeriodRepository) -> None:
        self.repository = repository

    def execute(
        self, key: tuple[str, ...]
    ) -> Result[RegistrationPeriod, ResourceError]:
        entity = self.repository.get_by_id(key[0])
        return (
            Ok(entity)
            if entity is not None
            else Err(ResourceNotFound("Registration Period"))
        )
