"""Simple operations for registration period."""

from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.enrollment.domain.entities.registration_period import (
    RegistrationPeriod,
)
from app.modules.enrollment.domain.repositories.registration_period_repository import (
    RegistrationPeriodRepository,
)
from app.shared.errors import (
    ResourceError,
    ResourceNotFound,
)


@dataclass(frozen=True, slots=True)
class GetRegistrationPeriod:
    key: tuple[str, ...]


class GetRegistrationPeriodHandler:
    def __init__(self, repository: RegistrationPeriodRepository) -> None:
        self.repository = repository

    def handle(
        self, query: GetRegistrationPeriod
    ) -> Result[RegistrationPeriod, ResourceError]:
        entity = self.repository.get_by_id(query.key[0])
        return (
            Success(entity)
            if entity is not None
            else Failure(ResourceNotFound("Registration Period"))
        )
